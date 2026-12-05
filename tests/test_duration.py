import json

import pytest

import estimate_duration as ed


@pytest.mark.parametrize(
    ("token", "words"),
    [
        ("Costco", 1),
        ("—", 0),
        ("7", 1),
        ("42", 1),
        ("2024.", 2),
        ("20,200", 4),
        ("$7.4", 4),        # seven point four dollars
        ("66%", 2),         # sixty-six percent
        ("1990s", 3),       # nineteen nineties
        ("$4,828,000,000", 7),
    ],
)
def test_spoken_words_in_token(token, words):
    assert ed.spoken_words_in_token(token) == words


def test_count_ignores_pause_markers():
    assert ed.count_spoken_words("One two [pause] three") == 3


def test_pause_seconds():
    text = "First... second [pause] third\n\nNew paragraph"
    expected = ed.ELLIPSIS_SECONDS + ed.PAUSE_MARKER_SECONDS + ed.PARAGRAPH_SECONDS
    assert ed.pause_seconds(text) == pytest.approx(expected)


def test_estimate_uses_pace():
    text = " ".join(["word"] * 155)
    assert ed.estimate(text, pace="documentary").seconds == 60.0
    assert ed.estimate(text, pace="energetic").seconds < 60.0
    assert ed.estimate(text, pace="calm").seconds > 60.0


def test_custom_wpm_overrides_pace():
    assert ed.estimate("a " * 100, wpm=200).seconds == 30.0


@pytest.mark.parametrize("bad", [{"pace": "turbo"}, {"wpm": 0}])
def test_invalid_rate(bad):
    with pytest.raises(ValueError):
        ed.estimate("hello", **bad)


def test_fit_to_target_advice():
    result = ed.Estimate(words=130, wpm=155, pauses_seconds=0, seconds=50.3)
    fit = ed.fit_to_target(result, 40)
    assert not fit["within_tolerance"]
    assert fit["advice"].startswith("cut about")
    assert ed.fit_to_target(result, 50)["advice"] == "on target"
    assert ed.fit_to_target(result, 70)["advice"].startswith("add about")


def test_cli_json(capsys):
    assert ed.main(["--text", "one two three", "--pace", "documentary", "--target", "2", "--json"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["words"] == 3
    assert out["fit"]["target_seconds"] == 2


def test_cli_reads_file(tmp_path, capsys):
    f = tmp_path / "n.txt"
    f.write_text("one two three four", encoding="utf-8")
    assert ed.main(["--file", str(f)]) == 0
    assert "4 spoken words" in capsys.readouterr().out
