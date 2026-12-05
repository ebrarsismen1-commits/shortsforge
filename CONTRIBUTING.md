# Contributing to ShortsForge

Thanks for helping. ShortsForge is small on purpose, so contributions that make the
skill more accurate, clearer, or easier to install are the most valuable.

## Good first contributions

- **A new example** in `examples/<niche>/`: `brief.md`, `package.json`, and the rendered `package.md`.
  Every claim must cite a page you actually opened, and the package must pass
  `validate_package.py --strict`.
- **Reference improvements**: sharper hook patterns, better visual prompt guidance, policy updates
  with a link to the official source.
- **Install notes** for an agent you have tested the skill with.

## Rules for content

- Never add an invented statistic or a source you did not read.
- Policy statements (YouTube, copyright) need a link to the official page and the date you checked it.
- Keep `SKILL.md` short. Put detail in `references/` and link it from the workflow step that needs it.
- Do not claim the score predicts views or revenue.

## Rules for code

- Scripts in `skills/youtube-shorts/scripts/` use the Python standard library only (Python 3.11+).
- Add or update tests in `tests/` for every behaviour change.
- If you change `short.schema.json`, update the template, the examples, and the parity tests.
- If you change an example's `package.json`, re-render its `package.md`:
  `python skills/youtube-shorts/scripts/render_package.py examples/<niche>/package.json -o examples/<niche>/package.md`

## Running checks

```bash
pip install -r requirements-dev.txt
pytest
```

## Pull requests

Keep each PR to one topic, describe what changed and why, and note anything you could not verify.
