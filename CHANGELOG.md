# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [0.1.0] - 2026-12-06

### Added
- `youtube-shorts` Agent Skill with an 11-step workflow: brief, research, hooks, script,
  storyboard, visual prompts, sound, metadata, compliance, editorial score, export.
- Reference guides: research and verification, hooks, storytelling, retention, visual prompts,
  monetization and policy, copyright, scoring.
- Production package contract `short.schema.json` (JSON Schema 2020-12) and templates.
- `estimate_duration.py`: spoken-duration estimate with pace profiles and target fitting.
- `validate_package.py`: dependency-free schema validation plus production rules for sourcing,
  timing, hooks, metadata, compliance, and score arithmetic.
- `render_package.py`: Markdown review document from a package.
- Examples for finance (Costco, THE MONEY FILES profile), technology (GPS and relativity),
  and history (Eiffel Tower and radio).
- pytest suite, including parity tests against `jsonschema` and Agent Skills format checks.
- GitHub Actions CI for Python 3.11, 3.12, and 3.13.

[0.1.0]: https://github.com/ebrarsismen1-commits/shortsforge/releases/tag/v0.1.0
