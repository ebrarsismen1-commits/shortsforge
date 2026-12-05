"""The built-in validator must agree with the reference jsonschema library."""
import copy
import json

import pytest

import validate_package as vp
from conftest import EXAMPLES

jsonschema = pytest.importorskip("jsonschema")


def test_schema_is_valid_draft_2020_12(schema):
    jsonschema.Draft202012Validator.check_schema(schema)


@pytest.mark.parametrize("path", EXAMPLES, ids=lambda p: p.parent.name)
def test_examples_valid_in_both(schema, path):
    pkg = json.loads(path.read_text(encoding="utf-8"))
    assert list(jsonschema.Draft202012Validator(schema).iter_errors(pkg)) == []
    assert vp.schema_errors(pkg, schema) == []


MUTATIONS = {
    "missing_required": lambda p: p.pop("brief"),
    "wrong_type": lambda p: p["brief"].__setitem__("target_duration_seconds", "forty"),
    "bool_is_not_integer": lambda p: p["storyboard"][0].__setitem__("scene", True),
    "enum": lambda p: p["hooks"][0].__setitem__("type", "clickbait"),
    "const": lambda p: p["compliance"].__setitem__("auto_publish", True),
    "pattern": lambda p: p["metadata"]["hashtags"].append("no-hash"),
    "max_length": lambda p: p["metadata"].__setitem__("title", "t" * 101),
    "min_items": lambda p: p["research"].__setitem__("sources", []),
    "maximum": lambda p: p["brief"].__setitem__("target_duration_seconds", 181),
    "additional_property": lambda p: p.__setitem__("extra", 1),
    "ref_target": lambda p: p["quality"]["scores"]["originality"].__setitem__("score", 0),
}


@pytest.mark.parametrize("name", sorted(MUTATIONS))
def test_mutations_rejected_by_both(schema, _finance, name):
    pkg = copy.deepcopy(_finance)
    MUTATIONS[name](pkg)
    assert list(jsonschema.Draft202012Validator(schema).iter_errors(pkg)), "jsonschema accepted it"
    assert vp.schema_errors(pkg, schema), "built-in validator accepted it"
