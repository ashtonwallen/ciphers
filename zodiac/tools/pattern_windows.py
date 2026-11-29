"""How many stretches of ordinary English fit the Z13 and Z32 repeat patterns?

Slides a 13- and a 32-letter window over the 28-million-letter corpus (see ngrams.py) and counts windows whose
letters satisfy the cipher's repeats (same glyph -> same letter). Variants:
  homophonic        repeats only (the Zodiac system: different glyphs may share a letter)
  strict            also different glyphs -> different letters (simple substitution)
  +Z408 key / +Z340 key   glyphs shared with a solved cipher must also take that cipher's letter
"word-aligned" counts only windows that start and end on word boundaries (i.e. whole-word phrases).

The point: a pattern that thousands of book passages satisfy cannot single out one plaintext.
Writes results/pattern_windows.json.
"""
import glob
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from ciphers import KEY340, KEY408, Z13, Z32, equal_groups  # noqa: E402
from ngrams import CORPUS  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def load():
    letters, starts = [], []
    for f in sorted(glob.glob(str(CORPUS / "*.txt"))):
        if f.endswith(".raw.txt"):
            continue
        for w in re.findall(r"[A-Za-z]+", open(f, encoding="utf-8", errors="ignore").read()):
            w = w.upper()
            letters.append(w)
            starts.append(len(w))
    text = "".join(letters)
    x = np.frombuffer(text.encode(), np.uint8) - 65
    ws = np.zeros(len(x) + 1, bool)
    ws[np.cumsum([0] + starts)] = True  # word starts (and end sentinel)
    return text, x, ws


def scan(text, x, ws, tokens, key=None, strict=False, keep=25):
    n = len(tokens)
    N = len(x) - n + 1
    ok = np.ones(N, bool)
    for g in equal_groups(tokens):
        for p in g[1:]:
            ok &= x[g[0]:g[0] + N] == x[p:p + N]
    if key:
        for i, t in enumerate(tokens):
            if t in key:
                ok &= x[i:i + N] == ord(key[t]) - 65
    idx = np.flatnonzero(ok)
    if strict:
        keep_idx = []
        for i in idx:
            m = {}
            good = True
            for t, c in zip(tokens, text[i:i + n]):
                if m.setdefault(t, c) != c:
                    good = False
                    break
            if good and len(set(m.values())) == len(m):
                keep_idx.append(i)
        idx = np.array(keep_idx, dtype=np.int64)
    aligned = idx[ws[idx] & ws[idx + n]] if len(idx) else idx
    distinct = {text[i:i + n] for i in idx}
    dal = sorted({text[i:i + n] for i in aligned})
    return {"windows": int(N), "fits": int(len(idx)), "distinct_fits": len(distinct),
            "word_aligned_fits": int(len(aligned)), "distinct_word_aligned": len(dal),
            "rate": len(idx) / N, "examples_word_aligned": dal[:keep]}


def main():
    text, x, ws = load()
    out = {}
    for name, toks in [("Z13", Z13), ("Z32", Z32)]:
        for label, key, strict in [("homophonic", None, False), ("strict", None, True),
                                   ("homophonic+Z408key", KEY408, False), ("homophonic+Z340key", KEY340, False)]:
            r = scan(text, x, ws, toks, key, strict)
            out[f"{name} {label}"] = r
            print(f"{name} {label:<20} fits {r['fits']:>9,} ({r['rate']:.2e}), distinct {r['distinct_fits']:>8,}, "
                  f"whole-word {r['distinct_word_aligned']:>7,}  e.g. {r['examples_word_aligned'][:3]}")
    (ROOT / "results" / "pattern_windows.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
