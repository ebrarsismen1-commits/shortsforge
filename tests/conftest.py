import copy
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = ROOT / "skills" / "youtube-shorts"
SCRIPTS = SKILL_DIR / "scripts"
EXAMPLES = sorted((ROOT / "examples").glob("*/package.json"))

sys.path.insert(0, str(SCRIPTS))


@pytest.fixture(scope="session")
def schema() -> dict:
    return json.loads((SKILL_DIR / "assets" / "short.schema.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def _finance() -> dict:
    return json.loads((ROOT / "examples" / "finance" / "package.json").read_text(encoding="utf-8"))


@pytest.fixture
def pkg(_finance) -> dict:
    """A fresh, valid package that each test may mutate."""
    return copy.deepcopy(_finance)
