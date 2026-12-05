"""Checks the skill folder against the Agent Skills specification (agentskills.io)."""
import re

from conftest import SKILL_DIR

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def frontmatter() -> tuple[dict[str, str], str]:
    text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    assert text.startswith("---\n"), "SKILL.md must start with YAML frontmatter"
    raw, body = text[4:].split("\n---\n", 1)
    fields: dict[str, str] = {}
    key = None
    for line in raw.splitlines():
        m = re.match(r"^([a-z_-]+):\s*(.*)$", line)
        if m:
            key, value = m.group(1), m.group(2)
            fields[key] = "" if value in (">-", ">", "|") else value.strip('"')
        elif key and line.startswith("  "):
            fields[key] = (fields[key] + " " + line.strip()).strip()
    return fields, body


def test_required_fields():
    fields, _ = frontmatter()
    assert fields.get("name")
    assert fields.get("description")


def test_name_rules():
    name = frontmatter()[0]["name"]
    assert NAME_RE.match(name)
    assert len(name) <= 64
    assert name == SKILL_DIR.name, "name must match the folder name"


def test_description_length():
    assert len(frontmatter()[0]["description"]) <= 1024


def test_body_is_concise():
    assert len(frontmatter()[1].splitlines()) < 500


def test_linked_files_exist():
    _, body = frontmatter()
    links = re.findall(r"\]\(((?:references|assets|scripts)/[^)#]+)\)", body)
    assert links, "expected links to bundled files"
    for link in links:
        assert (SKILL_DIR / link).is_file(), f"broken link: {link}"


def test_mentioned_scripts_exist():
    _, body = frontmatter()
    for script in set(re.findall(r"scripts/[a-z_]+\.py", body)):
        assert (SKILL_DIR / script).is_file(), script


def test_every_reference_is_linked():
    _, body = frontmatter()
    for ref in (SKILL_DIR / "references").glob("*.md"):
        assert f"references/{ref.name}" in body, f"{ref.name} is never referenced from SKILL.md"
