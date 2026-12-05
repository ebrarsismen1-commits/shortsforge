#!/usr/bin/env python3
"""Render a ShortsForge package as a Markdown review document.

Usage:
    python render_package.py package.json [-o package.md]
"""
from __future__ import annotations

import argparse
import json
import sys
from typing import Any

SCORE_LABELS = {
    "hook_strength": "Hook strength",
    "curiosity_gap": "Curiosity gap",
    "retention_potential": "Retention potential",
    "originality": "Originality",
    "visual_potential": "Visual potential",
    "audience_relevance": "Audience relevance",
    "factual_confidence": "Factual confidence",
}
VERDICT_LABELS = {
    "production_ready": "Production ready",
    "revise": "Revise",
    "reject": "Reject",
}


def _cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ").strip() or "-"


def _ts(seconds: float) -> str:
    return f"{int(seconds // 60)}:{seconds % 60:04.1f}"


def render(pkg: dict[str, Any]) -> str:
    brief, research, meta = pkg["brief"], pkg["research"], pkg["metadata"]
    comp, quality, script = pkg["compliance"], pkg["quality"], pkg["script"]
    hooks = pkg["hooks"]
    scenes = pkg["storyboard"]
    runtime = scenes[-1]["end"] if scenes else 0
    lines: list[str] = []
    add = lines.append

    add(f"# {meta['title']}")
    add("")
    channel = f" for {brief['channel']}" if brief.get("channel") else ""
    add(f"> {brief['topic']}{channel}. Angle: {brief['angle']}")
    add("")
    add(f"**Audience:** {brief['audience']['description']} ({brief['audience']['region']}, "
        f"{brief['audience']['language']})  ")
    add(f"**Runtime:** {runtime:.1f}s (target {brief['target_duration_seconds']}s), "
        f"{len(scenes)} scenes, {script['word_count']} words at {script['pace']} pace  ")
    add(f"**Verdict:** {VERDICT_LABELS[quality['verdict']]} ({quality['overall']}/10)  ")
    add("**Status:** draft. Requires human approval; never auto-published.")
    add("")

    add("## Hooks")
    add("")
    add("| | Type | Hook | Claims |")
    add("| --- | --- | --- | --- |")
    for h in hooks:
        mark = "**selected**" if h["selected"] else h["id"]
        add(f"| {mark} | {h['type']} | {_cell(h['text'])} | {', '.join(h['claim_ids']) or '-'} |")
    chosen = next((h for h in hooks if h["selected"]), None)
    if chosen and chosen.get("selection_reason"):
        add("")
        add(f"Why: {chosen['selection_reason']}")
    add("")

    add("## Narration")
    add("")
    add(script["narration"])
    add("")
    if script.get("voice_direction"):
        add(f"*Voice:* {script['voice_direction']}")
        add("")

    add("## Storyboard")
    add("")
    add("| # | Time | Narration | On screen | Visual | Claims |")
    add("| --- | --- | --- | --- | --- | --- |")
    for s in scenes:
        add(f"| {s['scene']} | {_ts(s['start'])}-{_ts(s['end'])} | {_cell(s['narration'])} | "
            f"{_cell(s['on_screen_text'])} | {s['visual']['type']}: {_cell(s['visual']['description'])} | "
            f"{', '.join(s['claim_ids']) or '-'} |")
    add("")

    add("## Visual prompts")
    add("")
    for s in scenes:
        v = s["visual"]
        add(f"**Scene {s['scene']}** ({v['type']})")
        add("")
        if v.get("image_prompt"):
            add(f"- Image: {v['image_prompt']}")
        if v.get("video_prompt"):
            add(f"- Motion: {v['video_prompt']}")
        if v.get("camera"):
            add(f"- Camera: {v['camera']}")
        audio = s.get("audio") or {}
        if audio.get("sfx") or audio.get("music"):
            add(f"- Audio: {'; '.join(x for x in (audio.get('sfx'), audio.get('music')) if x)}")
        add("")

    sd = pkg["sound_design"]
    add("## Sound design")
    add("")
    add(f"- Voice: {sd['voice']}")
    add(f"- Music: {sd['music']}")
    if sd.get("notes"):
        add(f"- Notes: {sd['notes']}")
    add("")

    add("## Research")
    add("")
    add(f"Question: {research['question']}")
    add("")
    for src in research["sources"]:
        add(f"- **{src['id']}** {src['title']}, {src['publisher']} ({src['type']}, {src['reliability']} "
            f"reliability, accessed {src['accessed']}). {src['url']}")
    add("")
    add("| Claim | Status | Sources | Note |")
    add("| --- | --- | --- | --- |")
    for c in research["claims"]:
        add(f"| {c['id']}: {_cell(c['text'])} | {c['status']} | {', '.join(c['source_ids'])} | "
            f"{_cell(c.get('note', ''))} |")
    add("")

    add("## Publishing metadata")
    add("")
    add(f"**Title:** {meta['title']}")
    for alt in meta.get("alt_titles", []):
        add(f"  - alt: {alt}")
    add("")
    add("**Description:**")
    add("")
    add("```text")
    add(meta["description"])
    add("```")
    add("")
    add(f"**Hashtags:** {' '.join(meta['hashtags'])}")
    if meta.get("pinned_comment"):
        add("")
        add(f"**Pinned comment:** {meta['pinned_comment']}")
    add("")

    add("## Compliance")
    add("")
    add(f"- Synthetic content disclosure: **{comp['synthetic_disclosure']}**. {comp['disclosure_reason']}")
    if comp.get("disclaimer"):
        add(f"- Disclaimer: {comp['disclaimer']}")
    if comp.get("human_input"):
        add(f"- Human contribution: {comp['human_input']}")
    for note in comp["asset_notes"]:
        add(f"- {note}")
    add("- Human approval required before publishing: yes. Auto-publish: no.")
    add("")

    add("## Editorial score")
    add("")
    add("Editorial checklist, not a prediction of views or revenue.")
    add("")
    add("| Dimension | Score | Why |")
    add("| --- | --- | --- |")
    for key, label in SCORE_LABELS.items():
        item = quality["scores"][key]
        add(f"| {label} | {item['score']}/10 | {_cell(item['rationale'])} |")
    add(f"| **Overall** | **{quality['overall']}/10** | {VERDICT_LABELS[quality['verdict']]} |")
    add("")
    add("Improvements:")
    add("")
    for imp in quality["improvements"]:
        add(f"- {imp}")
    add("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Render a ShortsForge package as Markdown.")
    parser.add_argument("package", help="path to package.json")
    parser.add_argument("-o", "--output", help="write to this file instead of stdout")
    args = parser.parse_args(argv)
    try:
        with open(args.package, encoding="utf-8") as fh:
            text = render(json.load(fh))
    except (OSError, json.JSONDecodeError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.output:
        with open(args.output, "w", encoding="utf-8") as fh:
            fh.write(text)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
