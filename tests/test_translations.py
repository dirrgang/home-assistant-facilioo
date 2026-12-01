"""English and German translations stay complete and consistent."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

TRANSLATIONS = (
    Path(__file__).resolve().parents[1] / "custom_components" / "facilioo" / "translations"
)


def _leaves(data: Any, path: str = "") -> dict[str, str]:
    if not isinstance(data, dict):
        return {path: data}
    result: dict[str, str] = {}
    for key, value in data.items():
        result |= _leaves(value, f"{path}.{key}" if path else key)
    return result


def _placeholders(text: str) -> set[str]:
    return set(re.findall(r"{(\w+)}", text))


def _load(language: str) -> dict[str, str]:
    return _leaves(json.loads((TRANSLATIONS / f"{language}.json").read_text(encoding="utf-8")))


def test_german_covers_exactly_the_english_keys() -> None:
    """A missing or stale German string fails the build instead of showing English."""
    assert set(_load("de")) == set(_load("en"))


def test_placeholders_match() -> None:
    """Both languages use the same placeholders, so formatting cannot fail at runtime."""
    english, german = _load("en"), _load("de")
    mismatched = [
        key
        for key in english.keys() & german.keys()
        if _placeholders(english[key]) != _placeholders(german[key])
    ]
    assert not mismatched
