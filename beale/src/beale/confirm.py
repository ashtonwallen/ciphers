"""Confirmation step for units above tau (criteria.md amendment A3, added after the secondary run).

A unit's z uses an s.d. pooled over its shuffled rows. When the 90% filter leaves very few offsets
(often one), that s.d. rests on 3 degrees of freedom and the real row's z can be huge while the
shuffles' own leave-one-out z stays bounded. Every unit above tau is therefore rescored at its
best offset against 200 fresh shuffles (new seed), which gives a stable z.
"""
from __future__ import annotations

import json

import numpy as np

from . import corpus, ngram, search, text
from .paths import RESULTS

N_SHUF = 200
SEED = 2026


def unit_letters(t: str, unit: str) -> np.ndarray:
    vname, mode, scan = unit.split("|")
    v = next(v for v in text.VARIANTS if v.name == vname)
    L = text.letter_array(text.words(t, v), mode)
    return L[::-1].copy() if scan == "reversed" else L


def main(summary_name: str = "summary_known90.json", out_name: str = "confirm_known90.json",
         min_known: float = 0.9) -> list[dict]:
    s = json.loads((RESULTS / summary_name).read_text())
    logp = ngram.load()
    stacks = search.cipher_stacks()
    todo = {}
    for c, v in s["ciphers"].items():
        for r in v["top"]:
            if r["T"] > v["tau"]:
                todo.setdefault(r["text"], []).append(r)
    rng = np.random.default_rng(SEED)
    out = []
    for tid, _, t in corpus.iter_texts():
        for r in todo.get(tid, []):
            c = stacks[r["cipher"]][0]
            L = unit_letters(t, r["unit"])
            st = np.stack([c] + [rng.permutation(c) for _ in range(N_SHUF)])
            S = search.offset_scores(L, st, np.array([r["offset"]]), logp, min_known)[:, 0]
            z = float((S[0] - S[1:].mean()) / S[1:].std(ddof=1))
            out.append({"cipher": r["cipher"], "text": tid, "title": r["title"], "unit": r["unit"],
                        "offset": r["offset"], "n_offsets": r["n_offsets"], "T": r["T"], "z_200": z,
                        "p_200": float((S[1:] >= S[0]).mean())})
    out.sort(key=lambda r: (r["cipher"], -r["T"]))
    (RESULTS / out_name).write_text(json.dumps(out, indent=1))
    for r in out:
        print(r["cipher"], r["text"], r["unit"], r["n_offsets"], round(r["T"], 2), "z_200", round(r["z_200"], 2))
    return out


if __name__ == "__main__":
    main()
