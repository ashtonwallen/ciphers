"""Reconciled cipher texts (see data/transcriptions.md)."""
from __future__ import annotations

import re
from functools import cache

from .paths import DATA

CIPHERS = DATA / "ciphers"


@cache
def load(name: str, edition: str = "printed") -> tuple[int, ...]:
    """edition 'printed' = the numbers as printed in the 1885 pamphlet;
    'b2fixed' (B2 only) also applies the two typesetting fixes justified in transcriptions.md."""
    fn = CIPHERS / f"{name.lower()}{'' if edition == 'printed' else '_' + edition}.txt"
    return tuple(int(x) for x in re.findall(r"\d+", fn.read_text()))


@cache
def b2_plaintext() -> str:
    return re.sub(r"[^a-z]", "", (CIPHERS / "b2_plaintext.txt").read_text().lower())
