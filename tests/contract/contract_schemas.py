import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource
from referencing.exceptions import NoSuchResource

ROOT = Path(__file__).resolve().parents[2]
SCHEMAS = {
    path.stem.removesuffix(".schema"): json.loads(path.read_text())
    for path in sorted((ROOT / "contracts" / "v1").glob("*.schema.json"))
}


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
