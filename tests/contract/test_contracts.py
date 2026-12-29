import json
from copy import deepcopy
from datetime import datetime
from pathlib import Path
from urllib.parse import urljoin
from uuid import UUID

import pytest
from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource
from referencing.exceptions import NoSuchResource, Unresolvable

from network_test_platform.viewer import (
    ViewerRequest,
    ViewerStatus,
    ViewerTarget,
    validate_ready_viewer,
)

ROOT = Path(__file__).resolve().parents[2]
SCHEMAS = {
    path.stem.removesuffix(".schema"): json.loads(path.read_text())
    for path in sorted((ROOT / "contracts" / "v1").glob("*.schema.json"))
}
FIXTURES = Path(__file__).parent / "fixtures"
VALID = {
    path.stem: json.loads(path.read_text()) for path in sorted((FIXTURES / "valid").glob("*.json"))
}
INVALID = json.loads((FIXTURES / "invalid.json").read_text())


def refuse_external_resource(uri):
    raise NoSuchResource(ref=uri)


REGISTRY = Registry(retrieve=refuse_external_resource).with_resources(
    (schema["$id"], Resource.from_contents(schema)) for schema in SCHEMAS.values()
)


def validator(name):
    schema_name = "worker-event" if name.endswith("-event") else name
    if name.startswith("parameter-set-manifest"):
        schema_name = "parameter-set-manifest"
    return Draft202012Validator(
        SCHEMAS[schema_name], registry=REGISTRY, format_checker=FormatChecker()
    )


def references(value):
    if isinstance(value, dict):
        if "$ref" in value:
            yield value["$ref"]
        for child in value.values():
            yield from references(child)
    elif isinstance(value, list):
        for child in value:
            yield from references(child)


@pytest.mark.parametrize("name", SCHEMAS)
def test_schemas_and_all_references_are_valid_offline(name):
    schema = SCHEMAS[name]
    assert schema["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    Draft202012Validator.check_schema(schema)
    for reference in references(schema):
        REGISTRY.resolver().lookup(urljoin(schema["$id"], reference))


def test_unregistered_reference_fails_without_network_access():
    external = Draft202012Validator(
        {"$ref": "https://not-registered.invalid/schema"}, registry=REGISTRY
    )
    with pytest.raises(Unresolvable):
        external.validate({})


@pytest.mark.parametrize("name", VALID)
def test_positive_fixtures(name):
    validator(name).validate(VALID[name])


@pytest.mark.parametrize(
    "testcase_id",
    ["9000001", "synthetic_case", "synthetic-connectivity", "UpperCase_ID"],
)
def test_numeric_and_named_testcase_selections(testcase_id):
    message = deepcopy(VALID["execution-job"])
    message["testcase"]["testcase_id"] = testcase_id
    validator("execution-job").validate(message)


def test_synthetic_catalogue_selections_are_valid_job_selections():
    catalogue = VALID["testcase-catalogue"]
    validator("testcase-catalogue").validate(catalogue)
    for vendor, operating_systems in catalogue["vendors"].items():
        for os_name, entries in operating_systems.items():
            for entry in entries:
                message = deepcopy(VALID["execution-job"])
                message["testcase"] = {
                    "testcase_id": entry["testcase_id"],
                    "vendor": vendor,
                    "os": os_name,
                }
                validator("execution-job").validate(message)


@pytest.mark.parametrize("field", ["vendor", "os"])
@pytest.mark.parametrize("value", ["", "../synthetic", "_synthetic\n", "9" * 65, 123])
def test_invalid_job_vendor_and_os(field, value):
    message = deepcopy(VALID["execution-job"])
    message["testcase"][field] = value
    assert not validator("execution-job").is_valid(message)


@pytest.mark.parametrize("case", INVALID, ids=lambda case: case["name"])
def test_negative_fixtures(case):
    message = deepcopy(VALID[case["base"]])
    target = message
    for key in case["path"][:-1]:
        target = target[key]
    field = case["path"][-1]
    if case["operation"] == "remove":
        del target[field]
    elif case["operation"] in {"add", "replace"}:
        assert (field in target) == (case["operation"] == "replace")
        target[field] = case["value"]
    else:
        pytest.fail(f"Unknown negative fixture operation: {case['operation']}")

    errors = list(validator(case["base"]).iter_errors(message))
    assert any(
        error.validator == case["validator"] and list(error.absolute_path) == case["error_path"]
        for error in errors
    ), [error.message for error in errors]


@pytest.mark.parametrize(
    "name",
    [
        "execution-job",
        "worker-event",
        "artifact-metadata",
        "testcase-catalogue",
        "archive-association",
        "viewer-request",
        "viewer-status",
        "parameter-set-manifest",
        "inventory-manifest",
    ],
)
def test_every_envelope_required_field_is_enforced(name):
    fixture_name = name
    schema_name = name
    if name == "parameter-set-manifest":
        fixture_name = "parameter-set-manifest"
    for field in SCHEMAS[schema_name]["required"]:
        message = deepcopy(VALID[fixture_name])
        del message[field]
        assert any(error.validator == "required" for error in validator(name).iter_errors(message))


@pytest.mark.parametrize(
    "mutation",
    [
        lambda value: value["files"]["params.yaml"].update(present=False),
        lambda value: value["files"].update(
            {"private.yaml": {"present": True, "size_bytes": 1, "sha256": "a" * 64}}
        ),
        lambda value: (
            value["files"]["trafficgen.yaml"].update({"present": True, "size_bytes": 1})
            or value["files"]["trafficgen.yaml"].pop("sha256")
        ),
        lambda value: value["files"]["ai_params.yaml"].update(
            {"present": False, "sha256": "a" * 64}
        ),
    ],
)
def test_parameter_manifest_rejects_invalid_file_presence_shapes(mutation):
    manifest = deepcopy(VALID["parameter-set-manifest"])
    mutation(manifest)
    assert not validator("parameter-set-manifest").is_valid(manifest)


@pytest.mark.parametrize(
    "lifecycle", ["interrupted", "unknown", "cancellation_requested", "cancelled"]
)
def test_uncertain_and_cancelled_lifecycle_does_not_imply_cleanup_or_verdict(lifecycle):
    message = deepcopy(VALID["worker-event"])
    message["status"].update(lifecycle=lifecycle, verdict="unknown", cleanup="unknown")
    validator("worker-event").validate(message)


@pytest.mark.parametrize("summary", ["EXECUTED", "ERROR"])
def test_legacy_summary_does_not_establish_a_test_verdict(summary):
    message = deepcopy(VALID["executed-unknown-event"])
    message["status"]["framework_summary"] = summary
    validator("worker-event").validate(message)
    assert message["status"]["verdict"] == "unknown"


@pytest.mark.parametrize("state", ["starting", "ready", "failed", "expired", "stopped"])
def test_viewer_states_and_state_specific_fields(state):
    message = deepcopy(VALID["viewer-status"])
    message["state"] = state
    if state != "ready":
        del message["url"]
        del message["expires_at"]
    if state == "failed":
        message["error_code"] = "startup_failed"
    validator("viewer-status").validate(message)
    if state == "ready":
        for field in ("url", "expires_at"):
            missing = deepcopy(message)
            del missing[field]
            assert not validator("viewer-status").is_valid(missing)
    else:
        message["url"] = VALID["viewer-status"]["url"]
        assert not validator("viewer-status").is_valid(message)


@pytest.mark.parametrize(
    ("name", "field", "value"),
    [
        ("archive-association", "archive_ref", "../synthetic.zip"),
        ("archive-association", "size_bytes", 0),
        ("archive-association", "path", "/synthetic/archive.zip"),
        ("viewer-request", "command", "synthetic-command"),
        ("viewer-request", "host", "viewer.example.invalid"),
        ("viewer-status", "url", "javascript:synthetic"),
        ("viewer-status", "url", "http://viewer.example.invalid:8080/?token=synthetic"),
        ("viewer-status", "url", "http://viewer.example.invalid:8080/../archive"),
        ("viewer-status", "error_code", "startup_failed"),
        ("viewer-status", "state", "passed"),
        ("viewer-status", "sequence", 0),
    ],
)
def test_invalid_archive_and_viewer_messages(name, field, value):
    message = deepcopy(VALID[name])
    message[field] = value
    assert not validator(name).is_valid(message)


def test_failed_viewer_requires_a_safe_error_code():
    message = deepcopy(VALID["viewer-status"])
    message["state"] = "failed"
    del message["url"]
    del message["expires_at"]
    assert not validator("viewer-status").is_valid(message)
    message["error_code"] = "/synthetic/private/path"
    assert not validator("viewer-status").is_valid(message)


def test_synthetic_archive_request_and_status_map_to_a_validated_link():
    association = VALID["archive-association"]
    request = VALID["viewer-request"]
    status = VALID["viewer-status"]
    for name in ("archive-association", "viewer-request", "viewer-status"):
        validator(name).validate(VALID[name])
    assert association["context"] == request["context"] == status["context"]
    assert association["archive_ref"] == request["archive_ref"] == status["archive_ref"]
    assert association["worker_id"] == status["worker_id"]
    target = ViewerTarget(
        execution_id=UUID(association["context"]["execution_id"]),
        attempt_id=UUID(association["context"]["attempt_id"]),
        correlation_id=UUID(association["context"]["correlation_id"]),
        archive_ref=UUID(association["archive_ref"]),
        worker_id=association["worker_id"],
    )
    link = validate_ready_viewer(
        ViewerRequest(
            request_id=UUID(request["request_id"]),
            target=target,
            created_at=datetime.fromisoformat(request["created_at"]),
            expires_at=datetime.fromisoformat(request["expires_at"]),
        ),
        ViewerStatus(
            request_id=UUID(status["request_id"]),
            target=target,
            state=status["state"],
            occurred_at=datetime.fromisoformat(status["occurred_at"]),
            expires_at=datetime.fromisoformat(status["expires_at"]),
            url=status["url"],
        ),
        now=datetime.fromisoformat("2026-01-01T10:01:02Z"),
        allowed_host="viewer.example.invalid",
        allowed_ports=frozenset({8080}),
        allowed_scheme="http",
    )
    assert link == status["url"]
