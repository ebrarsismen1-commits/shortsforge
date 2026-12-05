---
name: youtube-shorts
description: >-
  Research, script, storyboard, and quality-check original, faceless YouTube
  Shorts for any niche and audience. Produces a source-backed production
  package (hooks, narration, timestamped storyboard, image/video prompts,
  voiceover, metadata, compliance notes, editorial score) as JSON plus
  Markdown. Use when asked to create a Short, short-form video script, viral
  hook, storyboard, AI visual prompts, or Shorts publishing metadata.
license: MIT
compatibility: >-
  Works in any Agent Skills client. Web search/fetch is strongly recommended
  for research. Python 3.11+ (standard library only) runs the bundled scripts.
metadata:
  project: ShortsForge
  version: "0.1.0"
  repository: https://github.com/ebrarsismen1-commits/shortsforge
---

# ShortsForge: YouTube Shorts production

Turn a one-line request ("a 40-second Short about how Costco makes money, for
US viewers") into a production-ready package that a human can review, voice,
edit, and publish. Every factual sentence must trace back to a source.

## Defaults

Use these unless the user says otherwise. Ask only when the topic itself is
missing; otherwise state the defaults you applied in the package `brief`.

| Setting | Default |
| --- | --- |
| Platform | YouTube Shorts, 9:16, 1080x1920 |
| Duration | 30-60 s (hard ceiling 180 s) |
| Language / region | English (US) / United States |
| Style | Faceless documentary, AI or stock visuals, voiceover |
| Pace | `documentary` (155 wpm), see `scripts/estimate_duration.py` |

## Workflow

Work through the steps in order. Read each reference file **only when you reach
the step that needs it**; do not load them all up front.

1. **Brief.** Capture topic, niche, audience, duration, style, and channel
   voice. If the user gives a channel profile, follow it. A filled-in profile
   lives in the repository at `examples/finance/channel-profile.md`.
2. **Research.** Read [references/research.md](references/research.md). Find
   2-5 reliable sources (one primary source is enough when it states every
   figure you use), log each one, and record every fact you might use as
   a claim with a status: `verified`, `derived` (arithmetic on verified
   claims), or `needs_review`. If you cannot browse, say so and mark claims
   `needs_review`; never present memory as verification.
3. **Hooks.** Read [references/hooks.md](references/hooks.md). Write three
   hooks of different types, each backed by claims. Select one and say why.
4. **Script.** Read [references/storytelling.md](references/storytelling.md)
   and [references/retention.md](references/retention.md). Write narration
   that fits the target duration, then measure it:
   `python scripts/estimate_duration.py --text "<narration>" --pace documentary`.
   Trim or expand until it lands within ±10% of the target.
5. **Storyboard.** Split the narration into contiguous scenes (usually 2-5 s
   each) with start/end times, on-screen text, and the claims each scene uses.
   Template: [assets/templates/storyboard.md](assets/templates/storyboard.md).
6. **Visual prompts.** Read
   [references/visual-prompts.md](references/visual-prompts.md). Give each
   scene an image prompt, a video (motion) prompt, and a camera move.
7. **Sound.** Voice direction, music mood, and SFX cues per scene.
8. **Metadata.** Title (100 characters or fewer), a description that lists the
   sources, and 3-5 hashtags.
9. **Compliance.** Read [references/copyright.md](references/copyright.md)
   and [references/monetization.md](references/monetization.md). Decide on
   the AI disclosure, note licensing risks, add a disclaimer for financial,
   medical, or legal topics.
10. **Score.** Read [references/scoring.md](references/scoring.md). Score the
    seven dimensions with a one-line rationale each, compute the weighted
    overall, and set the verdict by the rules in that file.
11. **Export and validate.** Fill
    [assets/templates/package.json](assets/templates/package.json) (schema:
    [assets/short.schema.json](assets/short.schema.json)), then run
    `python scripts/validate_package.py package.json`.
    Fix every error and re-run until it passes. Then render the review copy:
    `python scripts/render_package.py package.json -o package.md`.

## Non-negotiable rules

- Never invent facts, statistics, quotes, or sources. Never fabricate a URL.
- Every number on screen or in narration must come from a `verified` or
  `derived` claim. `needs_review` claims may be listed but not used.
- Do not copy or closely paraphrase another creator's script, title, or
  thumbnail text. Write original narration.
- No misleading financial claims: no promised returns, no "get rich" framing,
  no personalized investment advice. Add the disclaimer from
  `references/monetization.md` to finance topics.
- Use only visuals, music, and voices the user has the rights to. Do not
  imitate real people's voices or likenesses without permission.
- Flag the YouTube altered/synthetic content disclosure when realistic
  AI-generated people, places, or events appear.
- Set `human_approval_required: true` and `auto_publish: false`. Never upload,
  schedule, or publish anything yourself.
- Never promise views, virality, or revenue. The score is an editorial
  checklist, not a prediction.

## Output

Return both:

1. `package.json` that passes `validate_package.py`.
2. A short Markdown summary for the user: selected hook, narration, the scene
   table, the score card with verdict, and an explicit list of anything a
   human must check before publishing (claims to re-verify, rights to clear,
   disclosure to set).

If the user only wants one part (say, hooks or a title), produce that part
alone, but keep the research and sourcing rules.

## Scripts

All scripts use the Python standard library only. Run them from this skill's
directory, or pass absolute paths.

| Script | Purpose |
| --- | --- |
| `scripts/estimate_duration.py` | Spoken duration of narration at a given pace. |
| `scripts/validate_package.py` | Schema check plus timing, sourcing, scoring, and policy checks. |
| `scripts/render_package.py` | Renders a package as a Markdown review document. |
