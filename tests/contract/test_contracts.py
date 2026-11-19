import json
from copy import deepcopy
from pathlib import Path
from urllib.parse import urljoin

import pytest
from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource
from referencing.exceptions import NoSuchResource, Unresolvable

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


@pytest.mark.parametrize("name", ["execution-job", "worker-event", "artifact-metadata"])
def test_every_envelope_required_field_is_enforced(name):
    for field in SCHEMAS[name]["required"]:
        message = deepcopy(VALID[name])
        del message[field]
        assert any(error.validator == "required" for error in validator(name).iter_errors(message))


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
