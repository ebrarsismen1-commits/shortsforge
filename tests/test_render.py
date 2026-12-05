import json

import render_package as rp
from conftest import EXAMPLES


def test_render_contains_core_sections(pkg):
    md = rp.render(pkg)
    for heading in ("## Hooks", "## Narration", "## Storyboard", "## Visual prompts",
                    "## Research", "## Publishing metadata", "## Compliance", "## Editorial score"):
        assert heading in md
    assert pkg["metadata"]["title"] in md
    assert "never auto-published" in md
    assert md.count("\n| ") >= len(pkg["storyboard"])


def test_render_escapes_pipes(pkg):
    pkg["storyboard"][0]["on_screen_text"] = "A | B"
    assert "A \\| B" in rp.render(pkg)


def test_committed_markdown_is_up_to_date():
    for path in EXAMPLES:
        expected = rp.render(json.loads(path.read_text(encoding="utf-8")))
        assert (path.parent / "package.md").read_text(encoding="utf-8") == expected, (
            f"{path.parent.name}/package.md is stale; re-run render_package.py"
        )


def test_cli_writes_file(tmp_path):
    out = tmp_path / "out.md"
    assert rp.main([str(EXAMPLES[0]), "-o", str(out)]) == 0
    assert out.read_text(encoding="utf-8").startswith("# ")
