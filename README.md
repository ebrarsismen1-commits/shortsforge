# ShortsForge

**An open-source Agent Skill that teaches AI agents to research, script, storyboard, and quality-check original YouTube Shorts.**

[![CI](https://github.com/ebrarsismen1-commits/shortsforge/actions/workflows/ci.yml/badge.svg)](https://github.com/ebrarsismen1-commits/shortsforge/actions/workflows/ci.yml)
![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)
![No API key](https://img.shields.io/badge/API%20key-not%20required-brightgreen)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Ask your agent for *"a 40-second Short about how Costco makes money, for US viewers"* and get back a
production package you can actually use: three hooks, a timed narration, a scene-by-scene storyboard
with image and video prompts, sound cues, publishing metadata, a compliance check, and an explainable
editorial score. Every number in it traces back to a cited source.

This is not a prompt collection. It is a workflow the agent follows step by step, plus Python tools
that check the agent's work.

## Why it exists

AI can write a Short script in seconds. The hard parts are the ones that get faceless channels into
trouble: invented statistics, copied scripts, unlabelled synthetic media, and template content that
YouTube will not monetize. ShortsForge builds those checks into the process:

- **Sources before script.** Facts are logged as claims with a status (`verified`, `derived`,
  `needs_review`). Unverified claims cannot appear in the video; the validator enforces it.
- **Timing that adds up.** Narration length is measured, and scenes must form a gapless timeline.
- **Policy-aware.** Flags YouTube's altered/synthetic content disclosure, licensing risks, and
  finance disclaimers.
- **A human stays in charge.** Every package requires human approval. Nothing is ever published
  automatically.

## How it works

```mermaid
flowchart LR
    A[Request] --> B[Brief]
    B --> C[Research<br/>sources + claims]
    C --> D[3 hooks]
    D --> E[Script<br/>+ duration check]
    E --> F[Storyboard<br/>+ visual prompts]
    F --> G[Metadata<br/>+ compliance]
    G --> H[Editorial score]
    H --> I[package.json]
    I --> J{validate_package.py}
    J -- errors --> E
    J -- valid --> K[package.md<br/>for human review]
```

The skill uses **progressive disclosure**: the agent loads the short [`SKILL.md`](skills/youtube-shorts/SKILL.md)
first, then reads each reference file only at the step that needs it.

## Install

ShortsForge follows the open [Agent Skills](https://agentskills.io/specification) format. The skill
is the folder `skills/youtube-shorts/`; copy it to wherever your agent loads skills from.

```bash
git clone https://github.com/ebrarsismen1-commits/shortsforge.git
```

**Claude Code**, for all your projects:

```bash
mkdir -p ~/.claude/skills && cp -R shortsforge/skills/youtube-shorts ~/.claude/skills/
```

or for one project only, copy it into that project's `.claude/skills/` folder.

**OpenAI Codex**, for all your projects:

```bash
mkdir -p ~/.agents/skills && cp -R shortsforge/skills/youtube-shorts ~/.agents/skills/
```

or for one repository, copy it into `.agents/skills/` at the repository root. See the
[Codex skills docs](https://developers.openai.com/codex/skills) if your version uses a different path.

**Other agents** that support Agent Skills should work the same way (copy the folder into their skills
directory). They are untested so far; reports are welcome.

No API keys are needed. Web search or fetch in your agent makes the research step much stronger; without
it, the skill marks every fact `needs_review` and says so.

## Use

Just ask. The skill triggers on requests about Shorts, short-form scripts, hooks, or storyboards:

> Create a 40-second Short about how Costco makes money. Target US audiences.

> Give me three hook options for a Short on why the Eiffel Tower was supposed to be temporary.

> Turn this blog post into a 30-second Short storyboard with AI image prompts.

The agent returns a `package.json` and a readable summary. See the full output for the Costco example in
[`examples/finance/package.md`](examples/finance/package.md). Its score card looks like this:

| Dimension | Score | Why |
| --- | --- | --- |
| Hook strength | 8/10 | Brand named in the first word with a precise, counter-intuitive number. |
| Curiosity gap | 8/10 | The "what pays the bills" question stays open until scene 5. |
| Retention potential | 8/10 | Visual change every 2-4 s and a quotable payoff line. |
| Originality | 7/10 | Familiar topic, but the "membership that runs a store" framing gives it a distinct angle. |
| Visual potential | 7/10 | Strong data graphics; scenes 2 and 7 depend on generic stock B-roll. |
| Audience relevance | 9/10 | Costco is a near-universal US reference point and figures are in dollars. |
| Factual confidence | 9/10 | Every figure traces to Costco's own FY2024 release; derived ratios show their math. |
| **Overall** | **8.0/10** | Production ready |

> **The score is an editorial checklist, not a prediction.** It makes packages comparable and
> improvable. It does not estimate views or revenue. The plan is to calibrate it against real YouTube
> Analytics over time.

## Tools

Three standard-library Python scripts ship inside the skill, so they travel with it:

```bash
cd skills/youtube-shorts

# How long will this narration take to say? Fits it to a target length.
python scripts/estimate_duration.py --text "Costco keeps less than three cents..." --pace documentary --target 40

# Schema + production rules: sourcing, hooks, timeline, script length, metadata, compliance, score math
python scripts/validate_package.py ../../examples/finance/package.json --strict

# Human-readable review document
python scripts/render_package.py ../../examples/finance/package.json -o package.md
```

What `validate_package.py` checks:

| Area | Errors (package is invalid) | Warnings (a human should look) |
| --- | --- | --- |
| Structure | Anything that breaks [`short.schema.json`](skills/youtube-shorts/assets/short.schema.json) | |
| Sourcing | Unknown source/claim ids, duplicate ids, a `needs_review` claim used in the hook or a scene | Numbers on screen with no claim, unused sources, derived claims without arithmetic |
| Hooks | Not exactly one selected, repeated hook types | Missing selection reason, scene 1 not opening with the hook |
| Timeline | Gaps, overlaps, wrong order, not starting at 0, over 180 s | Scenes under 1 s or over 8 s, runtime far from target |
| Script | | Word count or duration out of line with the measured narration |
| Metadata | Title over 100 characters (schema) | Not 3-5 hashtags, no source link in the description |
| Compliance | Human approval off or auto-publish on (schema) | Realistic AI visuals marked "no disclosure", missing finance disclaimer |
| Score | Overall not the weighted mean, verdict not matching the rules | |

The schema validator is built in so the skill has zero dependencies; the test suite checks that it
agrees with the reference [`jsonschema`](https://pypi.org/project/jsonschema/) library.

## Examples

| Example | Niche | What it shows |
| --- | --- | --- |
| [How Costco makes money](examples/finance/) | Finance | Channel profile, one primary source, derived ratios, disclaimer |
| [Why GPS needs Einstein](examples/technology/) | Science | Several institutional sources, stylized illustrations |
| [How radio saved the Eiffel Tower](examples/history/) | History | A parked `needs_review` claim, archival rights notes |

The finance example uses the profile of **THE MONEY FILES**, a faceless Shorts channel about business,
wealth, and corporate stories, and the first channel using ShortsForge in production.

## Repository layout

```text
shortsforge/
├── skills/youtube-shorts/        # the skill: copy this folder to install
│   ├── SKILL.md                  # workflow and rules (loaded first)
│   ├── references/               # loaded step by step: research, hooks, storytelling,
│   │                             # retention, visual prompts, monetization, copyright, scoring
│   ├── assets/
│   │   ├── short.schema.json     # package contract (JSON Schema 2020-12)
│   │   └── templates/            # package.json, script.md, storyboard.md
│   └── scripts/                  # estimate_duration.py, validate_package.py, render_package.py
├── examples/                     # finance, technology, history: brief, package.json, package.md
├── tests/                        # pytest suite (scripts, schema parity, spec conformance, examples)
└── .github/workflows/ci.yml      # Python 3.11-3.13
```

## Development

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
pytest
```

## Roadmap

| Version | Scope | Status |
| --- | --- | --- |
| 0.1 | Skill workflow, references, JSON Schema, validator, duration estimator, renderer, editorial score, examples, CI | Released |
| 0.2 | Channel profile file format and series planning (several Shorts from one research pass) | Planned |
| 0.3 | YouTube Analytics import: compare scores with retention and calibrate weights | Planned |
| 0.4 | Thumbnail/cover frame prompts and A/B title sets | Planned |
| 0.5 | Adapters and install notes verified for more agents (Cursor, Gemini CLI, others) | Planned |
| 1.0 | Stable package schema and published hook-performance findings | Planned |
| 2.0 | Optional rendering pipeline (Remotion / FFmpeg) from a validated package | Exploring |

## Principles

- No invented facts, citations, or performance claims.
- No automatic publishing; a human approves every Short.
- No mandatory paid API; the skill works with whatever agent you already use.
- Original work only: no copied scripts, cloned voices, or generated logos.

## Contributing

Ideas, bug reports, and pull requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE)
