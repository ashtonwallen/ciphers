"""Word tokenisation with the numbering variants used throughout the search."""
from __future__ import annotations

import re
from dataclasses import dataclass

import numpy as np

DASHES = re.compile(r"--+|[—–‒―]")
APOS = "'’‘"


@dataclass(frozen=True)
class Variant:
    """How running text is cut into numbered words.

    hyphen:  "join" -> "self-evident" is one word; "split" -> two words.
    apos:    "join" -> "nature's" is one word; "split" -> "nature", "s".
    numerals: "keep" -> "1776" is a numbered word with no letter; "drop" -> not counted.
    """
    hyphen: str = "join"
    apos: str = "join"
    numerals: str = "keep"

    @property
    def name(self) -> str:
        return f"h{self.hyphen[0]}a{self.apos[0]}n{self.numerals[0]}"


VARIANTS = [Variant(h, a, n) for h in ("join", "split") for a in ("join", "split") for n in ("keep", "drop")]
BASE = Variant()


def words(text: str, v: Variant = BASE) -> list[str]:
    text = DASHES.sub(" ", text)
    if v.hyphen == "split":
        text = text.replace("-", " ")
    if v.apos == "split":
        text = re.sub(f"(?<=[A-Za-z])[{APOS}](?=[A-Za-z])", " ", text)
    out = []
    for tok in text.split():
        core = re.sub(r"^[^\w]+|[^\w]+$", "", tok)
        if not core:
            continue
        has_alpha = any(c.isalpha() for c in core)
        if not has_alpha and v.numerals == "drop":
            continue
        out.append(core)
    return out


def _letter(w: str, which: str) -> int:
    letters = [c for c in w.lower() if "a" <= c <= "z"]
    if not letters:
        return -1
    return ord(letters[0 if which == "first" else -1]) - 97


def letter_array(ws: list[str], which: str = "first") -> np.ndarray:
    """int8 array of letter codes 0..25 (-1 = word has no Latin letter)."""
    return np.array([_letter(w, which) for w in ws], dtype=np.int8)


def decode(cipher, letters: np.ndarray, offset: int = 0) -> str:
    """Cipher number n -> word n+offset (1-based). '?' when out of range or no letter."""
    out = []
    for n in cipher:
        i = n + offset - 1
        c = letters[i] if 0 <= i < len(letters) else -1
        out.append(chr(97 + c) if c >= 0 else "?")
    return "".join(out)
