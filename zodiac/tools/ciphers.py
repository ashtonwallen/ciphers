"""Zodiac cipher transcriptions in Oranchak's unified ASCII scheme (one character = one glyph across all four
ciphers). Sources and glyph legend: data/transcriptions.md; raw files in data/raw/.

Z13: letter of April 20, 1970 ("My name is -").  AENz0K0M0[NAM
Z32: "Button" letter of June 26, 1970, with the Phillips 66 map.  C9J|#Ok[AMf8?ORTGX6FDVj%HCELzPW9
"""
from pathlib import Path

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"

Z13 = list("AENz0K0M0[NAM")
Z32 = list("C9J|#Ok[AMf8?ORTGX6FDVj%HCELzPW9")


def _read(name):
    return "".join((RAW / name).read_text().split())


def _key(ct, pt):
    k = {}
    for c, p in zip(ct, pt):
        k.setdefault(c, p)
    return k


Z408_CT, Z408_PT = _read("viz_z408.txt"), _read("viz_z408-pt.txt")
Z340_CT, Z340_PT = _read("viz_z340.txt"), _read("viz_z340-pt.txt")
KEY408 = _key(Z408_CT, Z408_PT)
KEY340 = _key(Z340_CT, Z340_PT)


def apply_key(tokens, key):
    return "".join(key.get(t, "?") for t in tokens)


def pattern(tokens):
    first = {}
    return [first.setdefault(t, len(first)) for t in tokens]


def equal_groups(tokens):
    """Groups of positions (0-based) that must hold the same plaintext letter."""
    g = {}
    for i, t in enumerate(tokens):
        g.setdefault(t, []).append(i)
    return [v for v in g.values() if len(v) > 1]


if __name__ == "__main__":
    assert len(Z408_CT) == len(Z408_PT) == 408 and len(Z340_CT) == len(Z340_PT) == 340
    print("Z13 with Z408 key:", apply_key(Z13, KEY408))
    print("Z13 with Z340 key:", apply_key(Z13, KEY340))
    print("Z32 with Z408 key:", apply_key(Z32, KEY408))
    print("Z32 with Z340 key:", apply_key(Z32, KEY340))
    print("Z13 groups:", equal_groups(Z13), " Z32 groups:", equal_groups(Z32))
