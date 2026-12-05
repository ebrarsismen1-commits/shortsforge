#!/usr/bin/env python3
"""Estimate how long a narration takes to speak.

Standard library only. The estimate is a heuristic: it counts spoken words,
expands digits into the number of words a narrator would say, and adds time
for explicit pauses. Use it to fit a script to a target length, then confirm
with a real voiceover.

Examples:
    python estimate_duration.py --text "Costco made 7.4 billion dollars." --pace documentary
    python estimate_duration.py --file narration.txt --target 40
    echo "Some narration" | python estimate_duration.py --json
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from dataclasses import asdict, dataclass

PACES: dict[str, int] = {
    "calm": 140,
    "documentary": 155,
    "energetic": 175,
}
DEFAULT_PACE = "documentary"

PAUSE_MARKER_SECONDS = 0.5   # explicit [pause]
ELLIPSIS_SECONDS = 0.3       # "..." or "…"
PARAGRAPH_SECONDS = 0.4      # blank line between paragraphs
TARGET_TOLERANCE = 0.10      # ±10% counts as on target

_PAUSE_RE = re.compile(r"\[pause\]", re.IGNORECASE)
_ELLIPSIS_RE = re.compile(r"\.\.\.|…")
_PARAGRAPH_RE = re.compile(r"\n\s*\n")
_TOKEN_RE = re.compile(r"\S+")
_HAS_ALNUM = re.compile(r"[A-Za-z0-9]")


@dataclass(frozen=True)
class Estimate:
    words: int
    wpm: int
    pauses_seconds: float
    seconds: float


def _integer_words(digits: int) -> int:
    """Approximate spoken words for an integer with `digits` digits.

    7 -> "seven" (1), 42 -> "forty-two" (1), 365 -> "three sixty-five" (2),
    2024 -> "twenty twenty-four" (2), 20200 -> "twenty thousand two hundred" (4),
    7367000 -> "seven million three hundred..." (6).
    """
    if digits <= 2:
        return 1
    if digits <= 4:
        return 2
    if digits <= 6:
        return 4
    return 6


def spoken_words_in_token(token: str) -> int:
    """Number of words a narrator says for one whitespace-separated token."""
    if not _HAS_ALNUM.search(token):
        return 0  # dashes, bullets, stray punctuation
    if not any(ch.isdigit() for ch in token):
        return 1
    words = 0
    core = token.strip(".,;:!?\"'()[]")
    if core.startswith("$") or core.endswith("$"):
        words += 1  # "dollars"
    if core.endswith("%"):
        words += 1  # "percent"
    numeric = re.sub(r"[^0-9.]", "", core.replace(",", ""))
    integer, _, decimals = numeric.partition(".")
    integer = integer.lstrip("0") or "0"
    words += _integer_words(len(integer))
    if decimals:
        words += 1 + len(decimals)  # "point" + each digit
    # Letters glued to a number ("10km", "1990s", "4B") add one word.
    if re.search(r"[A-Za-z]", core):
        words += 1
    return words


def count_spoken_words(text: str) -> int:
    clean = _PAUSE_RE.sub(" ", text)
    return sum(spoken_words_in_token(tok) for tok in _TOKEN_RE.findall(clean))


def pause_seconds(text: str) -> float:
    return (
        len(_PAUSE_RE.findall(text)) * PAUSE_MARKER_SECONDS
        + len(_ELLIPSIS_RE.findall(text)) * ELLIPSIS_SECONDS
        + len(_PARAGRAPH_RE.findall(text.strip())) * PARAGRAPH_SECONDS
    )


def resolve_wpm(pace: str | None = None, wpm: int | None = None) -> int:
    if wpm is not None:
        if wpm <= 0:
            raise ValueError("wpm must be positive")
        return wpm
    pace = pace or DEFAULT_PACE
    if pace not in PACES:
        raise ValueError(f"unknown pace {pace!r}; choose from {', '.join(PACES)}")
    return PACES[pace]


def estimate(text: str, pace: str | None = None, wpm: int | None = None) -> Estimate:
    rate = resolve_wpm(pace, wpm)
    words = count_spoken_words(text)
    pauses = pause_seconds(text)
    seconds = round(words / rate * 60 + pauses, 1)
    return Estimate(words=words, wpm=rate, pauses_seconds=round(pauses, 1), seconds=seconds)


def fit_to_target(result: Estimate, target_seconds: float) -> dict:
    """Describe how far an estimate is from a target and how many words to change."""
    if target_seconds <= 0:
        raise ValueError("target must be positive")
    delta = result.seconds - target_seconds
    within = abs(delta) <= target_seconds * TARGET_TOLERANCE
    words_delta = math.ceil(abs(delta) * result.wpm / 60)
    if within:
        advice = "on target"
    elif delta > 0:
        advice = f"cut about {words_delta} words"
    else:
        advice = f"add about {words_delta} words"
    return {
        "target_seconds": target_seconds,
        "delta_seconds": round(delta, 1),
        "within_tolerance": within,
        "advice": advice,
    }


def _read_text(args: argparse.Namespace) -> str:
    if args.text is not None:
        return args.text
    if args.file is not None:
        with open(args.file, encoding="utf-8") as fh:
            return fh.read()
    if not sys.stdin.isatty():
        return sys.stdin.read()
    raise SystemExit("error: provide --text, --file, or pipe text on stdin")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    src = parser.add_mutually_exclusive_group()
    src.add_argument("--text", help="narration text")
    src.add_argument("--file", help="path to a UTF-8 text file")
    rate = parser.add_mutually_exclusive_group()
    rate.add_argument("--pace", choices=sorted(PACES), help=f"speaking pace (default {DEFAULT_PACE})")
    rate.add_argument("--wpm", type=int, help="custom words per minute")
    parser.add_argument("--target", type=float, help="target duration in seconds")
    parser.add_argument("--json", action="store_true", help="print JSON")
    args = parser.parse_args(argv)

    try:
        result = estimate(_read_text(args), pace=args.pace, wpm=args.wpm)
        fit = fit_to_target(result, args.target) if args.target else None
    except (ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.json:
        payload = asdict(result)
        if fit:
            payload["fit"] = fit
        print(json.dumps(payload, indent=2))
    else:
        print(f"{result.words} spoken words at {result.wpm} wpm "
              f"+ {result.pauses_seconds}s pauses = {result.seconds}s")
        if fit:
            print(f"target {fit['target_seconds']}s, delta {fit['delta_seconds']:+}s: {fit['advice']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
