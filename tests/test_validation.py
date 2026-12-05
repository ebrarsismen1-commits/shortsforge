import json

import pytest

import validate_package as vp
from conftest import EXAMPLES, SKILL_DIR


@pytest.mark.parametrize("path", EXAMPLES, ids=lambda p: p.parent.name)
def test_examples_pass_strict(path):
    report = vp.validate(json.loads(path.read_text(encoding="utf-8")))
    assert report.errors == []
    assert report.warnings == []
    assert report.stats["verdict"] == "production_ready"


def test_examples_exist():
    assert {p.parent.name for p in EXAMPLES} >= {"finance", "technology", "history"}


def test_template_has_every_required_key(schema):
    template = json.loads((SKILL_DIR / "assets" / "templates" / "package.json").read_text(encoding="utf-8"))

    def walk(node_schema, value, path):
        if "$ref" in node_schema:
            node_schema = vp._resolve(node_schema["$ref"], schema)
        if isinstance(value, dict):
            for key in node_schema.get("required", []):
                assert key in value, f"template missing {path}.{key}"
            for key, sub in node_schema.get("properties", {}).items():
                if key in value:
                    walk(sub, value[key], f"{path}.{key}")
        if isinstance(value, list) and "items" in node_schema:
            for i, item in enumerate(value):
                walk(node_schema["items"], item, f"{path}[{i}]")

    walk(schema, template, "$")


def codes(pkg):
    return vp.validate(pkg).codes()


# ---------------------------------------------------------------- schema layer

def test_missing_section(pkg):
    del pkg["quality"]
    assert "E_SCHEMA" in codes(pkg)


def test_auto_publish_must_be_false(pkg):
    pkg["compliance"]["auto_publish"] = True
    report = vp.validate(pkg)
    assert any(i.path == "$.compliance.auto_publish" for i in report.errors)


def test_human_approval_required(pkg):
    pkg["compliance"]["human_approval_required"] = False
    assert "E_SCHEMA" in codes(pkg)


def test_bad_url(pkg):
    pkg["research"]["sources"][0]["url"] = "costco.com"
    assert "E_SCHEMA" in codes(pkg)


def test_title_length(pkg):
    pkg["metadata"]["title"] = "x" * 101
    assert "E_SCHEMA" in codes(pkg)


def test_unknown_property(pkg):
    pkg["brief"]["mood"] = "excited"
    assert "E_SCHEMA" in codes(pkg)


def test_score_range(pkg):
    pkg["quality"]["scores"]["originality"]["score"] = 11
    assert "E_SCHEMA" in codes(pkg)


def test_needs_three_hooks(pkg):
    pkg["hooks"] = pkg["hooks"][:2]
    assert "E_SCHEMA" in codes(pkg)


# ---------------------------------------------------------------- rule layer

def test_exactly_one_selected_hook(pkg):
    for hook in pkg["hooks"]:
        hook["selected"] = True
    assert "E_HOOK_SELECTION" in codes(pkg)


def test_hook_types_must_differ(pkg):
    pkg["hooks"][1]["type"] = pkg["hooks"][0]["type"]
    assert "E_HOOK_TYPES" in codes(pkg)


def test_unknown_source(pkg):
    pkg["research"]["claims"][0]["source_ids"] = ["S9"]
    assert "E_UNKNOWN_SOURCE" in codes(pkg)


def test_unknown_claim_in_scene(pkg):
    pkg["storyboard"][0]["claim_ids"] = ["C99"]
    assert "E_UNKNOWN_CLAIM" in codes(pkg)


def test_duplicate_ids(pkg):
    pkg["research"]["claims"][1]["id"] = pkg["research"]["claims"][0]["id"]
    assert "E_DUPLICATE_ID" in codes(pkg)


def test_unverified_claim_cannot_be_used(pkg):
    used = pkg["storyboard"][0]["claim_ids"][0]
    next(c for c in pkg["research"]["claims"] if c["id"] == used)["status"] = "needs_review"
    pkg["quality"]["verdict"] = "revise"  # isolate the sourcing error from the verdict check
    assert "E_UNVERIFIED_CLAIM_USED" in codes(pkg)


def test_timeline_gap(pkg):
    pkg["storyboard"][2]["start"] += 1.0
    assert "E_TIMELINE_GAP" in codes(pkg)


def test_timeline_overlap(pkg):
    pkg["storyboard"][2]["start"] -= 1.0
    assert "E_TIMELINE_GAP" in codes(pkg)


def test_timeline_must_start_at_zero(pkg):
    pkg["storyboard"][0]["start"] = 0.5
    assert "E_TIMELINE_START" in codes(pkg)


def test_scene_order(pkg):
    pkg["storyboard"][1]["scene"] = 5
    assert "E_SCENE_ORDER" in codes(pkg)


def test_end_after_start(pkg):
    s = pkg["storyboard"][-1]
    s["end"] = s["start"]
    assert "E_SCENE_TIMING" in codes(pkg)


def test_too_long(pkg):
    pkg["storyboard"][-1]["end"] = 200
    assert "E_TOO_LONG" in codes(pkg)


def test_score_math(pkg):
    pkg["quality"]["overall"] = 9.9
    assert "E_SCORE_MATH" in codes(pkg)


def test_verdict_rules(pkg):
    pkg["quality"]["verdict"] = "reject"
    assert "E_VERDICT" in codes(pkg)


# ---------------------------------------------------------------- warnings

def test_narration_mismatch_warns(pkg):
    pkg["script"]["narration"] += " Extra sentence."
    assert "W_NARRATION_MISMATCH" in codes(pkg)


def test_unsourced_number_warns(pkg):
    pkg["storyboard"][3]["on_screen_text"] = "Only 12 cents"
    assert "W_UNSOURCED_NUMBER" in codes(pkg)


def test_finance_disclaimer_warns(pkg):
    pkg["compliance"].pop("disclaimer")
    assert "W_FINANCE_DISCLAIMER" in codes(pkg)


def test_realistic_ai_needs_disclosure_review(pkg):
    pkg["compliance"]["synthetic_disclosure"] = "not_required"
    assert "W_SYNTHETIC_DISCLOSURE" in codes(pkg)


def test_hashtag_count_warns(pkg):
    pkg["metadata"]["hashtags"] = ["#Costco"]
    assert "W_HASHTAG_COUNT" in codes(pkg)


def test_description_sources_warns(pkg):
    pkg["metadata"]["description"] = "No links here. " + pkg["compliance"]["disclaimer"]
    assert "W_DESCRIPTION_SOURCES" in codes(pkg)


# ---------------------------------------------------------------- scoring

def _scores(**overrides):
    base = dict.fromkeys(vp.WEIGHTS, 8)
    base.update(overrides)
    return base


def test_weights_sum_to_one():
    assert sum(vp.WEIGHTS.values()) == pytest.approx(1.0)


def test_overall_rounds_half_up_on_every_python():
    # Exactly 7.55 and 7.85: float sums round these differently on 3.11 and 3.12+.
    history = _scores(hook_strength=8, curiosity_gap=8, retention_potential=7, originality=7,
                      visual_potential=7, audience_relevance=8, factual_confidence=8)
    assert vp.compute_overall(history) == 7.6
    technology = _scores(hook_strength=9, curiosity_gap=7, retention_potential=8, originality=6,
                         visual_potential=8, audience_relevance=8, factual_confidence=9)
    assert vp.compute_overall(technology) == 7.9


def test_overall_is_weighted_mean():
    assert vp.compute_overall(_scores()) == 8.0
    assert vp.compute_overall(dict.fromkeys(vp.WEIGHTS, 10)) == 10.0


@pytest.mark.parametrize(
    ("scores", "needs_review", "verdict"),
    [
        (_scores(), False, "production_ready"),
        (_scores(), True, "revise"),
        (_scores(originality=5), False, "revise"),
        (_scores(factual_confidence=7), False, "revise"),
        (_scores(factual_confidence=3), False, "reject"),
        (dict.fromkeys(vp.WEIGHTS, 4), False, "reject"),
    ],
)
def test_expected_verdict(scores, needs_review, verdict):
    assert vp.expected_verdict(scores, vp.compute_overall(scores), needs_review) == verdict


# ---------------------------------------------------------------- CLI

def test_cli_valid(capsys):
    assert vp.main([str(EXAMPLES[0]), "--strict"]) == 0
    assert capsys.readouterr().out.strip().endswith("VALID")


def test_cli_invalid_json_report(tmp_path, pkg, capsys):
    pkg["quality"]["overall"] = 1.0
    f = tmp_path / "p.json"
    f.write_text(json.dumps(pkg), encoding="utf-8")
    assert vp.main([str(f), "--json"]) == 1
    report = json.loads(capsys.readouterr().out)
    assert report["valid"] is False
    assert report["errors"][0]["code"] == "E_SCORE_MATH"


def test_cli_strict_fails_on_warning(tmp_path, pkg):
    pkg["metadata"]["hashtags"] = ["#Costco"]
    f = tmp_path / "p.json"
    f.write_text(json.dumps(pkg), encoding="utf-8")
    assert vp.main([str(f)]) == 0
    assert vp.main([str(f), "--strict"]) == 1


def test_cli_missing_file():
    assert vp.main(["/nonexistent/package.json"]) == 2
