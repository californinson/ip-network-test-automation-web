import hashlib
import json
import stat
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from dataclasses import replace
from pathlib import Path
from threading import Barrier, Event

import pytest
import yaml
from runtime_inputs import (
    MAX_FILE_BYTES,
    AuthorizationBinding,
    AuthorizedInputs,
    InventorySnapshot,
    ParameterSnapshot,
    RuntimeInputError,
    manifest_digest,
    materialize_runtime_inputs,
    resolve_runtime_inputs,
)

FIXTURES = Path(__file__).parent / "fixtures"
VALID = FIXTURES / "valid"
INPUTS = FIXTURES / "runtime-inputs"


@pytest.mark.parametrize(
    ("name", "present_files"),
    [
        (
            "parameter-set-manifest",
            {"params.yaml", "trafficgen.yaml", "ai_params.yaml"},
        ),
        ("parameter-set-manifest-optional-omitted", {"params.yaml"}),
    ],
)
def test_parameter_manifest_matches_synthetic_input_bytes(name, present_files):
    manifest = json.loads((VALID / f"{name}.json").read_text())
    assert {name for name, metadata in manifest["files"].items() if metadata["present"]} == (
        present_files
    )
    for filename in present_files:
        content = (INPUTS / filename).read_bytes()
        assert manifest["files"][filename] == {
            "present": True,
            "size_bytes": len(content),
            "sha256": hashlib.sha256(content).hexdigest(),
        }
        assert isinstance(yaml.safe_load(content), dict)


def test_inventory_manifest_matches_synthetic_input_bytes():
    manifest = json.loads((VALID / "inventory-manifest.json").read_text())
    content = (INPUTS / "inventory.yaml").read_bytes()
    assert manifest["size_bytes"] == len(content)
    assert manifest["sha256"] == hashlib.sha256(content).hexdigest()


def test_job_references_synthetic_runtime_input_manifests():
    job = json.loads((VALID / "execution-job.json").read_text())
    parameters = json.loads((VALID / "parameter-set-manifest.json").read_text())
    inventory = json.loads((VALID / "inventory-manifest.json").read_text())
    assert job["runtime_inputs"] == {
        "parameter_set_ref": parameters["parameter_set_ref"],
        "inventory_ref": inventory["inventory_ref"],
    }

    # This fixture uses only ASCII strings, booleans and small integers.
    canonical = json.dumps(parameters, sort_keys=True, separators=(",", ":")).encode()
    assert job["reproducibility"]["parameter_set_sha256"] == hashlib.sha256(canonical).hexdigest()
    params = yaml.safe_load((INPUTS / "params.yaml").read_bytes())
    assert set(params["case"]) == {job["testcase"]["testcase_id"]}


def _fixture(name):
    return json.loads((VALID / f"{name}.json").read_text())


@pytest.fixture
def runtime_job():
    return _fixture("execution-job")


@pytest.fixture
def runtime_sources(runtime_job):
    manifest = _fixture("parameter-set-manifest")
    inventory = _fixture("inventory-manifest")
    return {
        "authorization": AuthorizedInputs(
            AuthorizationBinding.from_job(runtime_job),
            required_parameters=frozenset({"sample_count"}),
            allowed_hosts=frozenset({"router.example.invalid"}),
        ),
        "parameter_sets": {
            manifest["parameter_set_ref"]: ParameterSnapshot(
                manifest,
                {name: (INPUTS / name).read_bytes() for name in manifest["files"]},
            )
        },
        "inventories": {
            inventory["inventory_ref"]: InventorySnapshot(
                inventory, (INPUTS / "inventory.yaml").read_bytes()
            )
        },
    }


@pytest.mark.parametrize(
    ("section", "key", "changed"),
    [
        ("context", "execution_id", "55555555-5555-4555-8555-555555555555"),
        ("context", "attempt_id", "55555555-5555-4555-8555-555555555555"),
        ("testcase", "testcase_id", "other_case"),
        ("testcase", "vendor", "9other"),
        ("testcase", "os", "_other"),
        ("reproducibility", "catalogue_sha256", "d" * 64),
        ("reproducibility", "parameter_set_sha256", "d" * 64),
        ("runtime_inputs", "parameter_set_ref", "synthetic-other-parameters"),
        ("runtime_inputs", "inventory_ref", "synthetic-other-inventory"),
        (None, "requested_framework_revision", "d" * 40),
    ],
)
def test_authorization_binds_attempt_selection_and_snapshots_before_lookup(
    runtime_job, runtime_sources, tmp_path, section, key, changed
):
    fields = runtime_job if section is None else runtime_job[section]
    fields[key] = changed
    # Empty registries distinguish an authorization failure from a failed lookup.
    with (
        pytest.raises(RuntimeInputError, match="not authorized"),
        materialize_runtime_inputs(
            runtime_job,
            authorization=runtime_sources["authorization"],
            parameter_sets={},
            inventories={},
            parent=tmp_path,
        ),
    ):
        pytest.fail("An unauthorized job materialized inputs")
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("registry", ["parameter_sets", "inventories"])
def test_authorized_reference_must_exist(runtime_job, runtime_sources, registry):
    runtime_sources[registry].clear()
    with pytest.raises(RuntimeInputError, match="unavailable"):
        resolve_runtime_inputs(runtime_job, **runtime_sources)


@pytest.mark.parametrize(
    ("registry", "reference_field"),
    [("parameter_sets", "parameter_set_ref"), ("inventories", "inventory_ref")],
)
def test_manifest_reference_must_match_registry_key(
    runtime_job, runtime_sources, registry, reference_field
):
    reference = runtime_job["runtime_inputs"][reference_field]
    runtime_sources[registry][reference].manifest[reference_field] = "synthetic-other"
    with pytest.raises(RuntimeInputError, match="reference binding"):
        resolve_runtime_inputs(runtime_job, **runtime_sources)


def test_manifest_digest_must_match_authorized_job(runtime_job, runtime_sources):
    runtime_job["reproducibility"]["parameter_set_sha256"] = "d" * 64
    runtime_sources["authorization"] = replace(
        runtime_sources["authorization"],
        binding=AuthorizationBinding.from_job(runtime_job),
    )
    with pytest.raises(RuntimeInputError, match="Parameter manifest digest"):
        resolve_runtime_inputs(runtime_job, **runtime_sources)


@pytest.mark.parametrize("filename", ["params.yaml", "trafficgen.yaml", "inventory.yaml"])
def test_corrupt_content_never_creates_workspace(runtime_job, runtime_sources, tmp_path, filename):
    refs = runtime_job["runtime_inputs"]
    if filename == "inventory.yaml":
        inventories = runtime_sources["inventories"]
        inventory = inventories[refs["inventory_ref"]]
        inventories[refs["inventory_ref"]] = replace(
            inventory, content=b"x" * len(inventory.content)
        )
    else:
        snapshot = runtime_sources["parameter_sets"][refs["parameter_set_ref"]]
        snapshot.files[filename] = b"x" * len(snapshot.files[filename])

    with (
        pytest.raises(RuntimeInputError, match="length or digest"),
        materialize_runtime_inputs(runtime_job, **runtime_sources, parent=tmp_path),
    ):
        pytest.fail("Corrupt inputs were materialized")
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("filename", ["params.yaml", "trafficgen.yaml", "../outside.yaml"])
def test_runtime_file_presence_must_match_manifest(runtime_job, runtime_sources, filename):
    reference = runtime_job["runtime_inputs"]["parameter_set_ref"]
    files = runtime_sources["parameter_sets"][reference].files
    if filename in files:
        del files[filename]
    else:
        files[filename] = b"{}\n"
    with pytest.raises(RuntimeInputError, match="file presence"):
        resolve_runtime_inputs(runtime_job, **runtime_sources)


def test_omitted_optional_files_are_not_materialized(runtime_job, runtime_sources, tmp_path):
    manifest = _fixture("parameter-set-manifest-optional-omitted")
    reference = manifest["parameter_set_ref"]
    runtime_job["runtime_inputs"]["parameter_set_ref"] = reference
    runtime_job["reproducibility"]["parameter_set_sha256"] = manifest_digest(manifest)
    runtime_sources["authorization"] = replace(
        runtime_sources["authorization"],
        binding=AuthorizationBinding.from_job(runtime_job),
    )
    runtime_sources["parameter_sets"][reference] = ParameterSnapshot(
        manifest, {"params.yaml": (INPUTS / "params.yaml").read_bytes()}
    )

    with materialize_runtime_inputs(runtime_job, **runtime_sources, parent=tmp_path) as directory:
        assert {file.name for file in directory.iterdir()} == {
            "params.yaml",
            "inventory.yaml",
        }
    assert list(tmp_path.iterdir()) == []


def _authorize_test_file(job, sources, filename, content):
    reference = job["runtime_inputs"]["parameter_set_ref"]
    snapshot = sources["parameter_sets"][reference]
    snapshot.files[filename] = content
    snapshot.manifest["files"][filename] = {
        "present": True,
        "size_bytes": len(content),
        "sha256": hashlib.sha256(content).hexdigest(),
    }
    job["reproducibility"]["parameter_set_sha256"] = manifest_digest(snapshot.manifest)
    sources["authorization"] = replace(
        sources["authorization"], binding=AuthorizationBinding.from_job(job)
    )


@pytest.mark.parametrize(
    ("filename", "content", "message"),
    [
        ("params.yaml", b" " * (MAX_FILE_BYTES + 1), "fixture size"),
        ("params.yaml", b"\xff", "UTF-8"),
        ("params.yaml", b"null\n", "YAML mapping"),
        ("params.yaml", b"case: {}\ncase: {}\n", "unique strings"),
        ("params.yaml", b"case: &example {}\n", "anchors and aliases"),
        ("params.yaml", b"case: [\n", "UTF-8 YAML"),
        ("params.yaml", b"run_id: 1\n", "authorized testcase"),
        ("params.yaml", b'case: {"9000001": {}}\n', "catalogue policy"),
        (
            "params.yaml",
            b'case: {"9000001": {sample_count: 2, script: fake}}\n',
            "catalogue policy",
        ),
        ("trafficgen.yaml", b"{}\n", "cases mapping"),
        (
            "trafficgen.yaml",
            b'cases: {"9000001": {endpoint: "https://router.example.invalid"}}\n',
            "fixture policy",
        ),
        (
            "trafficgen.yaml",
            b'cases: {"9000001": {endpoint: "router.example.invalid:443"}}\n',
            "fixture policy",
        ),
        (
            "trafficgen.yaml",
            b'cases: {"9000001": {password: synthetic}}\n',
            "fixture policy",
        ),
        ("ai_params.yaml", b"case: {}\n", "empty AI defaults"),
    ],
)
def test_authorization_and_digests_do_not_skip_synthetic_yaml_policy(
    runtime_job, runtime_sources, filename, content, message
):
    _authorize_test_file(runtime_job, runtime_sources, filename, content)
    with pytest.raises(RuntimeInputError, match=message):
        resolve_runtime_inputs(runtime_job, **runtime_sources)


def test_synthetic_trafficgen_endpoint_can_match_allowed_hostname(runtime_job, runtime_sources):
    content = b'cases: {"9000001": {endpoint: router.example.invalid}}\n'
    _authorize_test_file(runtime_job, runtime_sources, "trafficgen.yaml", content)
    assert resolve_runtime_inputs(runtime_job, **runtime_sources)["trafficgen.yaml"] == content


def test_inventory_rejects_fields_outside_credential_free_fixture_shape(
    runtime_job, runtime_sources
):
    reference = runtime_job["runtime_inputs"]["inventory_ref"]
    content = b"devices: {router: {hostname: router.example.invalid, password: synthetic}}\n"
    manifest = {
        "manifest_version": 1,
        "inventory_ref": reference,
        "size_bytes": len(content),
        "sha256": hashlib.sha256(content).hexdigest(),
    }
    runtime_sources["inventories"][reference] = InventorySnapshot(manifest, content)
    with pytest.raises(RuntimeInputError, match="Inventory device is outside"):
        resolve_runtime_inputs(runtime_job, **runtime_sources)


def test_materialization_is_private_and_byte_exact(runtime_job, runtime_sources, tmp_path):
    with materialize_runtime_inputs(runtime_job, **runtime_sources, parent=tmp_path) as directory:
        assert stat.S_IMODE(directory.stat().st_mode) == 0o700
        assert {file.name for file in directory.iterdir()} == {
            "params.yaml",
            "trafficgen.yaml",
            "ai_params.yaml",
            "inventory.yaml",
        }
        for file in directory.iterdir():
            assert stat.S_IMODE(file.stat().st_mode) == 0o600
            assert file.read_bytes() == (INPUTS / file.name).read_bytes()
    assert not directory.exists()


def test_concurrent_authorized_attempts_do_not_share_files(runtime_job, runtime_sources, tmp_path):
    second_job = deepcopy(runtime_job)
    second_job["context"]["attempt_id"] = "55555555-5555-4555-8555-555555555555"
    second_authorization = replace(
        runtime_sources["authorization"],
        binding=AuthorizationBinding.from_job(second_job),
    )
    second_sources = {**runtime_sources, "authorization": second_authorization}
    both_ready = Barrier(2)
    first_closed = Event()

    def first_attempt():
        with materialize_runtime_inputs(runtime_job, **runtime_sources, parent=tmp_path) as first:
            (first / "params.yaml").write_bytes(b"synthetic local write")
            both_ready.wait(timeout=5)
        first_closed.set()
        return first

    with ThreadPoolExecutor(max_workers=1) as pool:
        first_result = pool.submit(first_attempt)
        with materialize_runtime_inputs(second_job, **second_sources, parent=tmp_path) as second:
            both_ready.wait(timeout=5)
            assert first_closed.wait(timeout=5)
            first = first_result.result(timeout=5)
            assert first != second
            assert not first.exists()
            assert (second / "params.yaml").read_bytes() == (INPUTS / "params.yaml").read_bytes()
    assert list(tmp_path.iterdir()) == []


def test_attempt_workspace_is_cleaned_up_after_exception(runtime_job, runtime_sources, tmp_path):
    with (
        pytest.raises(RuntimeError, match="synthetic attempt ended"),
        materialize_runtime_inputs(runtime_job, **runtime_sources, parent=tmp_path),
    ):
        raise RuntimeError("synthetic attempt ended")
    assert list(tmp_path.iterdir()) == []
