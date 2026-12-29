"""Offline ADR 0007 fixture resolver for synthetic inputs."""

import hashlib
import json
import os
from collections.abc import Iterator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any, Self

import yaml
from contract_schemas import validator

MAX_FILE_BYTES = 4096


class RuntimeInputError(ValueError):
    """Synthetic preparation failure with a message that omits input contents."""


@dataclass(frozen=True)
class AuthorizationBinding:
    execution_id: str
    attempt_id: str
    testcase_id: str
    vendor: str
    os: str
    framework_revision: str
    catalogue_sha256: str
    parameter_set_ref: str
    parameter_set_sha256: str
    inventory_ref: str

    @classmethod
    def from_job(cls, job: Mapping[str, Any]) -> Self:
        context = job["context"]
        testcase = job["testcase"]
        inputs = job["runtime_inputs"]
        reproducibility = job["reproducibility"]
        return cls(
            execution_id=context["execution_id"],
            attempt_id=context["attempt_id"],
            testcase_id=testcase["testcase_id"],
            vendor=testcase["vendor"],
            os=testcase["os"],
            framework_revision=job["requested_framework_revision"],
            catalogue_sha256=reproducibility["catalogue_sha256"],
            parameter_set_ref=inputs["parameter_set_ref"],
            parameter_set_sha256=reproducibility["parameter_set_sha256"],
            inventory_ref=inputs["inventory_ref"],
        )


@dataclass(frozen=True)
class AuthorizedInputs:
    binding: AuthorizationBinding
    required_parameters: frozenset[str]
    optional_parameters: frozenset[str] = frozenset()
    allowed_hosts: frozenset[str] = frozenset()


@dataclass(frozen=True)
class ParameterSnapshot:
    manifest: Mapping[str, Any]
    files: Mapping[str, bytes]


@dataclass(frozen=True)
class InventorySnapshot:
    manifest: Mapping[str, Any]
    content: bytes


class UniqueKeyLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        mapping = {}
        for key_node, value_node in node.value:
            key = self.construct_object(key_node, deep=deep)
            if not isinstance(key, str) or key in mapping:
                raise RuntimeInputError("YAML mapping keys must be unique strings.")
            mapping[key] = self.construct_object(value_node, deep=deep)
        return mapping


def _yaml_mapping(content: bytes) -> dict[str, Any]:
    try:
        text = content.decode("utf-8")
        if any(
            isinstance(token, (yaml.tokens.AnchorToken, yaml.tokens.AliasToken))
            for token in yaml.scan(text)
        ):
            raise RuntimeInputError("YAML anchors and aliases are outside the fixture policy.")
        result = yaml.load(text, Loader=UniqueKeyLoader)
    except (UnicodeError, RecursionError, yaml.YAMLError):
        raise RuntimeInputError("Runtime input is not supported UTF-8 YAML.") from None
    if not isinstance(result, dict):
        raise RuntimeInputError("Runtime input must contain a YAML mapping.")
    return result


def _verify_bytes(content: bytes, metadata: Mapping[str, Any]) -> None:
    if not 0 < len(content) <= MAX_FILE_BYTES:
        raise RuntimeInputError("Runtime input exceeds the fixture size limits.")
    if (
        len(content) != metadata["size_bytes"]
        or hashlib.sha256(content).hexdigest() != (metadata["sha256"])
    ):
        raise RuntimeInputError("Runtime input length or digest does not match the manifest.")


def manifest_digest(manifest: Mapping[str, Any]) -> str:
    """Canonical JSON for schema-validated fixture manifests with verified file sizes."""
    # The schema limits names and references to ASCII. Normalize JSON integers
    # (including equivalent integral floats) before serializing small file sizes.
    files = {
        name: {**metadata, "size_bytes": int(metadata["size_bytes"])}
        if metadata["present"]
        else metadata
        for name, metadata in manifest["files"].items()
    }
    canonical = json.dumps(
        {**manifest, "manifest_version": 1, "files": files},
        sort_keys=True,
        separators=(",", ":"),
    ).encode()
    return hashlib.sha256(canonical).hexdigest()


def _validate_parameters(files: Mapping[str, bytes], authorization: AuthorizedInputs) -> None:
    parameters = _yaml_mapping(files["params.yaml"])
    selection = authorization.binding.testcase_id
    cases = parameters.get("case")
    if set(parameters) != {"case"} or not isinstance(cases, dict) or set(cases) != {selection}:
        raise RuntimeInputError("Parameters must describe exactly the authorized testcase.")
    values = cases[selection]
    required = authorization.required_parameters
    if (
        not isinstance(values, dict)
        or not required <= values.keys() <= required | authorization.optional_parameters
        or any(type(value) not in {str, int, float, bool, type(None)} for value in values.values())
    ):
        raise RuntimeInputError("Parameters do not match the synthetic catalogue policy.")

    if "trafficgen.yaml" in files:
        trafficgen = _yaml_mapping(files["trafficgen.yaml"])
        cases = trafficgen.get("cases")
        if set(trafficgen) != {"cases"} or not isinstance(cases, dict):
            raise RuntimeInputError("Traffic-generator input must contain a cases mapping.")
        for config in cases.values():
            if config == {}:
                continue
            if (
                not isinstance(config, dict)
                or set(config) != {"endpoint"}
                or not isinstance(config["endpoint"], str)
                or config["endpoint"] not in authorization.allowed_hosts
            ):
                raise RuntimeInputError("Traffic-generator input is outside the fixture policy.")

    if "ai_params.yaml" in files and _yaml_mapping(files["ai_params.yaml"]):
        raise RuntimeInputError("The synthetic policy supports empty AI defaults.")


def _validate_inventory(content: bytes, allowed_hosts: frozenset[str]) -> None:
    inventory = _yaml_mapping(content)
    devices = inventory.get("devices")
    if set(inventory) != {"devices"} or not isinstance(devices, dict) or not devices:
        raise RuntimeInputError("Inventory must contain a non-empty devices mapping.")
    for device in devices.values():
        if (
            not isinstance(device, dict)
            or set(device) != {"hostname"}
            or not isinstance(device["hostname"], str)
            or device["hostname"] not in allowed_hosts
        ):
            raise RuntimeInputError("Inventory device is outside the fixture policy.")


def resolve_runtime_inputs(
    job: Mapping[str, Any],
    *,
    authorization: AuthorizedInputs,
    parameter_sets: Mapping[str, ParameterSnapshot],
    inventories: Mapping[str, InventorySnapshot],
) -> dict[str, bytes]:
    """Resolve authorized fixture references to verified fixed-name file contents."""
    if not validator("execution-job").is_valid(job):
        raise RuntimeInputError("Invalid execution job.")
    binding = AuthorizationBinding.from_job(job)
    if binding != authorization.binding:
        raise RuntimeInputError("Runtime inputs are not authorized for this job.")

    parameter_set = parameter_sets.get(binding.parameter_set_ref)
    inventory = inventories.get(binding.inventory_ref)
    if parameter_set is None or inventory is None:
        raise RuntimeInputError("An authorized runtime input reference is unavailable.")
    manifest = parameter_set.manifest
    if (
        not validator("parameter-set-manifest").is_valid(manifest)
        or manifest["parameter_set_ref"] != binding.parameter_set_ref
        or not validator("inventory-manifest").is_valid(inventory.manifest)
        or inventory.manifest["inventory_ref"] != binding.inventory_ref
    ):
        raise RuntimeInputError("Invalid runtime input manifest or reference binding.")

    files = dict(parameter_set.files)
    present = {name for name, metadata in manifest["files"].items() if metadata["present"]}
    if files.keys() != present:
        raise RuntimeInputError("Runtime file presence does not match the manifest.")
    for name in sorted(present):
        _verify_bytes(files[name], manifest["files"][name])
    _verify_bytes(inventory.content, inventory.manifest)
    if manifest_digest(manifest) != binding.parameter_set_sha256:
        raise RuntimeInputError("Parameter manifest digest does not match the authorized job.")

    _validate_parameters(files, authorization)
    _validate_inventory(inventory.content, authorization.allowed_hosts)
    return {**files, "inventory.yaml": inventory.content}


@contextmanager
def materialize_runtime_inputs(
    job: Mapping[str, Any],
    *,
    authorization: AuthorizedInputs,
    parameter_sets: Mapping[str, ParameterSnapshot],
    inventories: Mapping[str, InventorySnapshot],
    parent: Path,
) -> Iterator[Path]:
    """Write verified inputs under a trusted temporary parent for one synthetic attempt."""
    files = resolve_runtime_inputs(
        job,
        authorization=authorization,
        parameter_sets=parameter_sets,
        inventories=inventories,
    )
    with TemporaryDirectory(prefix="runtime-inputs-", dir=parent) as directory:
        workspace = Path(directory)
        for name, content in files.items():
            descriptor = os.open(workspace / name, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(descriptor, "wb") as stream:
                stream.write(content)
        yield workspace
