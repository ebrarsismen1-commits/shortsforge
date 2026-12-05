#!/usr/bin/env python3
"""Validate a ShortsForge production package.

Runs two layers of checks, using the Python standard library only:

1. Structure: the package against assets/short.schema.json (a built-in
   validator for the subset of JSON Schema the file uses).
2. Production rules: sourcing, hook selection, storyboard timing, script
   length, metadata, compliance, and score arithmetic.

Errors make the package invalid. Warnings are things a human should look at.

Usage:
    python validate_package.py package.json [--json] [--strict] [--schema PATH]

Exit codes: 0 valid, 1 invalid (or warnings with --strict), 2 could not run.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from estimate_duration import estimate  # noqa: E402

SKILL_DIR = Path(__file__).resolve().parent.parent
DEFAULT_SCHEMA = SKILL_DIR / "assets" / "short.schema.json"

SHORTS_MAX_SECONDS = 180
# Weights in whole percent so the overall score is exact integer arithmetic.
WEIGHT_PERCENT: dict[str, int] = {
    "hook_strength": 20,
    "curiosity_gap": 15,
    "retention_potential": 20,
    "originality": 15,
    "visual_potential": 10,
    "audience_relevance": 10,
    "factual_confidence": 10,
}
WEIGHTS: dict[str, float] = {k: v / 100 for k, v in WEIGHT_PERCENT.items()}
FINANCE_WORDS = ("finance", "money", "invest", "wealth", "stock", "crypto", "business", "economics")
TIMELINE_TOLERANCE = 0.05


# --------------------------------------------------------------------------
# Results
# --------------------------------------------------------------------------

@dataclass
class Issue:
    code: str
    path: str
    message: str

    def __str__(self) -> str:
        return f"[{self.code}] {self.path}: {self.message}"


@dataclass
class Report:
    errors: list[Issue] = field(default_factory=list)
    warnings: list[Issue] = field(default_factory=list)
    stats: dict[str, Any] = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return not self.errors

    def error(self, code: str, path: str, message: str) -> None:
        self.errors.append(Issue(code, path, message))

    def warn(self, code: str, path: str, message: str) -> None:
        self.warnings.append(Issue(code, path, message))

    def codes(self) -> set[str]:
        return {i.code for i in self.errors + self.warnings}

    def to_dict(self) -> dict[str, Any]:
        return {
            "valid": self.ok,
            "errors": [vars(i) for i in self.errors],
            "warnings": [vars(i) for i in self.warnings],
            "stats": self.stats,
        }


# --------------------------------------------------------------------------
# Minimal JSON Schema validator (the subset used by short.schema.json)
# --------------------------------------------------------------------------

_TYPES = {
    "object": dict,
    "array": list,
    "string": str,
    "boolean": bool,
    "null": type(None),
}


def _is_type(value: Any, name: str) -> bool:
    if name == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if name == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    return isinstance(value, _TYPES[name])


def _resolve(ref: str, root: dict) -> dict:
    if not ref.startswith("#/"):
        raise ValueError(f"only local $ref is supported: {ref}")
    node: Any = root
    for part in ref[2:].split("/"):
        node = node[part]
    return node


def schema_errors(value: Any, schema: dict, root: dict | None = None, path: str = "$") -> list[Issue]:
    """Return schema violations as Issues with code E_SCHEMA."""
    root = root if root is not None else schema
    if "$ref" in schema:
        return schema_errors(value, _resolve(schema["$ref"], root), root, path)

    out: list[Issue] = []

    def fail(msg: str) -> None:
        out.append(Issue("E_SCHEMA", path, msg))

    expected = schema.get("type")
    if expected is not None:
        names = expected if isinstance(expected, list) else [expected]
        if not any(_is_type(value, n) for n in names):
            fail(f"expected {' or '.join(names)}, got {type(value).__name__}")
            return out

    if "const" in schema and value != schema["const"]:
        fail(f"must be {json.dumps(schema['const'])}")
    if "enum" in schema and value not in schema["enum"]:
        fail(f"must be one of {schema['enum']}")

    if isinstance(value, str):
        if "minLength" in schema and len(value) < schema["minLength"]:
            fail(f"shorter than {schema['minLength']} characters")
        if "maxLength" in schema and len(value) > schema["maxLength"]:
            fail(f"longer than {schema['maxLength']} characters ({len(value)})")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            fail(f"does not match pattern {schema['pattern']}")

    if _is_type(value, "number"):
        if "minimum" in schema and value < schema["minimum"]:
            fail(f"below minimum {schema['minimum']}")
        if "maximum" in schema and value > schema["maximum"]:
            fail(f"above maximum {schema['maximum']}")

    if isinstance(value, list):
        if "minItems" in schema and len(value) < schema["minItems"]:
            fail(f"needs at least {schema['minItems']} items")
        if "maxItems" in schema and len(value) > schema["maxItems"]:
            fail(f"allows at most {schema['maxItems']} items")
        if "items" in schema:
            for i, item in enumerate(value):
                out += schema_errors(item, schema["items"], root, f"{path}[{i}]")

    if isinstance(value, dict):
        props = schema.get("properties", {})
        for key in schema.get("required", []):
            if key not in value:
                out.append(Issue("E_SCHEMA", f"{path}.{key}", "is required"))
        for key, item in value.items():
            if key in props:
                out += schema_errors(item, props[key], root, f"{path}.{key}")
            elif schema.get("additionalProperties") is False:
                out.append(Issue("E_SCHEMA", f"{path}.{key}", "is not an allowed property"))
    return out


# --------------------------------------------------------------------------
# Scoring
# --------------------------------------------------------------------------

def compute_overall(scores: dict[str, int]) -> float:
    """Weighted mean rounded half up to one decimal (7.55 -> 7.6).

    Integer arithmetic keeps the result identical on every Python version;
    float sums differ between 3.11 and 3.12+ at exact .x5 boundaries.
    """
    hundredths = sum(scores[k] * w for k, w in WEIGHT_PERCENT.items())
    return float((Decimal(hundredths) / 100).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def expected_verdict(scores: dict[str, int], overall: float, used_needs_review: bool) -> str:
    if overall < 5.0 or scores["factual_confidence"] < 4:
        return "reject"
    if (
        used_needs_review
        or min(scores.values()) < 6
        or scores["factual_confidence"] < 8
        or overall < 7.5
    ):
        return "revise"
    return "production_ready"


# --------------------------------------------------------------------------
# Production rules
# --------------------------------------------------------------------------

def _normalize(text: str) -> str:
    text = re.sub(r"\[pause\]", " ", text, flags=re.IGNORECASE)
    return re.sub(r"\s+", " ", text).strip().lower()


def _duplicates(items: list[str]) -> set[str]:
    seen: set[str] = set()
    dupes: set[str] = set()
    for item in items:
        (dupes if item in seen else seen).add(item)
    return dupes


def check_rules(pkg: dict, report: Report) -> None:
    research = pkg["research"]
    sources = research["sources"]
    claims = research["claims"]
    hooks = pkg["hooks"]
    scenes = pkg["storyboard"]
    script = pkg["script"]
    brief = pkg["brief"]

    # --- ids and references -------------------------------------------------
    source_ids = [s["id"] for s in sources]
    claim_ids = [c["id"] for c in claims]
    for label, ids in (("research.sources", source_ids), ("research.claims", claim_ids),
                       ("hooks", [h["id"] for h in hooks])):
        for dup in sorted(_duplicates(ids)):
            report.error("E_DUPLICATE_ID", label, f"id {dup} is used more than once")

    known_sources = set(source_ids)
    claim_by_id = {c["id"]: c for c in claims}
    cited_sources: set[str] = set()
    for i, claim in enumerate(claims):
        for sid in claim["source_ids"]:
            cited_sources.add(sid)
            if sid not in known_sources:
                report.error("E_UNKNOWN_SOURCE", f"research.claims[{i}]",
                             f"claim {claim['id']} cites unknown source {sid}")
        if claim["status"] == "derived" and not claim.get("note"):
            report.warn("W_DERIVED_NO_NOTE", f"research.claims[{i}]",
                        f"derived claim {claim['id']} should show its arithmetic in 'note'")
    for sid in sorted(known_sources - cited_sources):
        report.warn("W_UNUSED_SOURCE", "research.sources", f"source {sid} is not cited by any claim")

    def check_claim_refs(ids: list[str], path: str) -> None:
        for cid in ids:
            if cid not in claim_by_id:
                report.error("E_UNKNOWN_CLAIM", path, f"unknown claim {cid}")

    # --- hooks --------------------------------------------------------------
    selected = [h for h in hooks if h["selected"]]
    if len(selected) != 1:
        report.error("E_HOOK_SELECTION", "hooks", f"exactly one hook must be selected, found {len(selected)}")
    for dup in sorted(_duplicates([h["type"] for h in hooks])):
        report.error("E_HOOK_TYPES", "hooks", f"hook type '{dup}' is used more than once; vary the types")
    for i, hook in enumerate(hooks):
        check_claim_refs(hook["claim_ids"], f"hooks[{i}]")
    if len(selected) == 1:
        hook = selected[0]
        if not hook.get("selection_reason"):
            report.warn("W_HOOK_REASON", "hooks", f"selected hook {hook['id']} has no selection_reason")
        first = scenes[0]["narration"] if scenes else ""
        if _normalize(hook["text"]) not in _normalize(first) and _normalize(first) not in _normalize(hook["text"]):
            report.warn("W_HOOK_NOT_OPENING", "storyboard[0].narration",
                        "scene 1 narration does not start with the selected hook")

    # --- storyboard timeline ------------------------------------------------
    for i, scene in enumerate(scenes):
        path = f"storyboard[{i}]"
        if scene["scene"] != i + 1:
            report.error("E_SCENE_ORDER", path, f"scene number {scene['scene']} should be {i + 1}")
        if scene["end"] <= scene["start"]:
            report.error("E_SCENE_TIMING", path, "end must be after start")
        if i == 0 and abs(scene["start"]) > TIMELINE_TOLERANCE:
            report.error("E_TIMELINE_START", path, "first scene must start at 0")
        if i > 0:
            gap = scene["start"] - scenes[i - 1]["end"]
            if abs(gap) > TIMELINE_TOLERANCE:
                kind = "gap" if gap > 0 else "overlap"
                report.error("E_TIMELINE_GAP", path, f"{kind} of {abs(gap):.2f}s after scene {i}")
        length = scene["end"] - scene["start"]
        if length < 1.0 or length > 8.0:
            report.warn("W_SCENE_LENGTH", path, f"scene lasts {length:.1f}s; aim for 2-5s")
        check_claim_refs(scene["claim_ids"], path)
        if not scene["claim_ids"] and re.search(r"\d", scene["on_screen_text"] + scene["narration"]):
            report.warn("W_UNSOURCED_NUMBER", path, "shows or says a number but lists no claim_ids")

    total = scenes[-1]["end"] if scenes else 0.0
    target = brief["target_duration_seconds"]
    if total > SHORTS_MAX_SECONDS:
        report.error("E_TOO_LONG", "storyboard", f"runtime {total:.1f}s exceeds {SHORTS_MAX_SECONDS}s")
    if target and abs(total - target) > target * 0.15:
        report.warn("W_RUNTIME_TARGET", "storyboard", f"runtime {total:.1f}s is far from target {target}s")

    # --- claims actually used ---------------------------------------------------
    used: set[str] = set()
    for hook in selected:
        used.update(hook["claim_ids"])
    for scene in scenes:
        used.update(scene["claim_ids"])
    used_needs_review = sorted(c for c in used if claim_by_id.get(c, {}).get("status") == "needs_review")
    for cid in used_needs_review:
        report.error("E_UNVERIFIED_CLAIM_USED", "storyboard",
                     f"claim {cid} is needs_review and cannot be used in the hook or scenes")

    # --- script -------------------------------------------------------------
    measured = estimate(script["narration"], pace=script["pace"])
    if abs(measured.words - script["word_count"]) > 3:
        report.warn("W_WORD_COUNT", "script.word_count",
                    f"says {script['word_count']}, measured {measured.words}")
    if abs(measured.seconds - script["estimated_seconds"]) > max(1.5, measured.seconds * 0.1):
        report.warn("W_ESTIMATE", "script.estimated_seconds",
                    f"says {script['estimated_seconds']}s, measured {measured.seconds}s")
    if abs(total - measured.seconds) > max(2.0, measured.seconds * 0.15):
        report.warn("W_RUNTIME_VS_SCRIPT", "storyboard",
                    f"runtime {total:.1f}s vs estimated narration {measured.seconds}s")
    joined = " ".join(s["narration"] for s in scenes)
    if _normalize(joined) != _normalize(script["narration"]):
        report.warn("W_NARRATION_MISMATCH", "storyboard",
                    "scene narration joined together differs from script.narration")

    # --- metadata -----------------------------------------------------------
    meta = pkg["metadata"]
    tags = meta["hashtags"]
    if not 3 <= len(tags) <= 5:
        report.warn("W_HASHTAG_COUNT", "metadata.hashtags", f"{len(tags)} hashtags; 3-5 keeps them focused")
    for dup in sorted(_duplicates([t.lower() for t in tags])):
        report.warn("W_HASHTAG_DUPLICATE", "metadata.hashtags", f"{dup} appears twice")
    if not any(s["url"] in meta["description"] for s in sources):
        report.warn("W_DESCRIPTION_SOURCES", "metadata.description", "list at least one source URL")

    # --- compliance ---------------------------------------------------------
    comp = pkg["compliance"]
    topic_text = " ".join([brief["niche"], brief.get("channel", ""), brief["topic"]]).lower()
    if any(w in topic_text for w in FINANCE_WORDS):
        disclaimer = comp.get("disclaimer", "")
        if not disclaimer or disclaimer not in meta["description"]:
            report.warn("W_FINANCE_DISCLAIMER", "compliance.disclaimer",
                        "finance topic: add a disclaimer and include it in the description")
    ai_scenes = [s["scene"] for s in scenes if s["visual"]["type"] in ("ai_image", "ai_video")]
    if ai_scenes and comp["synthetic_disclosure"] == "not_required":
        report.warn("W_SYNTHETIC_DISCLOSURE", "compliance.synthetic_disclosure",
                    f"scenes {ai_scenes} use AI visuals; confirm none look realistic, or use 'review'")

    # --- quality ------------------------------------------------------------
    quality = pkg["quality"]
    scores = {k: v["score"] for k, v in quality["scores"].items()}
    overall = compute_overall(scores)
    if abs(overall - quality["overall"]) > 0.05:
        report.error("E_SCORE_MATH", "quality.overall", f"says {quality['overall']}, weighted total is {overall}")
    verdict = expected_verdict(scores, overall, bool(used_needs_review))
    if quality["verdict"] != verdict:
        report.error("E_VERDICT", "quality.verdict", f"says {quality['verdict']}, rules give {verdict}")

    report.stats.update({
        "runtime_seconds": round(total, 1),
        "target_seconds": target,
        "scenes": len(scenes),
        "spoken_words": measured.words,
        "estimated_narration_seconds": measured.seconds,
        "sources": len(sources),
        "claims_used": len(used),
        "overall": overall,
        "verdict": verdict,
    })


# --------------------------------------------------------------------------
# Entry points
# --------------------------------------------------------------------------

def load_schema(path: Path = DEFAULT_SCHEMA) -> dict:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def validate(pkg: Any, schema: dict | None = None) -> Report:
    report = Report()
    report.errors.extend(schema_errors(pkg, schema or load_schema()))
    if report.errors:
        return report  # rule checks assume a well-formed package
    check_rules(pkg, report)
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate a ShortsForge production package.")
    parser.add_argument("package", help="path to package.json")
    parser.add_argument("--schema", type=Path, default=DEFAULT_SCHEMA, help="schema path")
    parser.add_argument("--json", action="store_true", help="print a JSON report")
    parser.add_argument("--strict", action="store_true", help="treat warnings as errors")
    args = parser.parse_args(argv)

    try:
        with open(args.package, encoding="utf-8") as fh:
            pkg = json.load(fh)
        schema = load_schema(args.schema)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    report = validate(pkg, schema)
    failed = bool(report.errors) or (args.strict and bool(report.warnings))

    if args.json:
        print(json.dumps(report.to_dict(), indent=2))
    else:
        for issue in report.errors:
            print(f"ERROR   {issue}")
        for issue in report.warnings:
            print(f"WARNING {issue}")
        if report.stats:
            s = report.stats
            print(f"{s['scenes']} scenes, {s['runtime_seconds']}s (target {s['target_seconds']}s), "
                  f"{s['spoken_words']} words, {s['sources']} sources, "
                  f"score {s['overall']} -> {s['verdict']}")
        print("INVALID" if failed else "VALID")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
