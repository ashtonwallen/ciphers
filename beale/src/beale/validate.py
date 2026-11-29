"""Positive-control injection test (criteria.md section 5, PC2).

Synthetic ciphers are made the way a careful-but-human Beale might have made them,
from a random corpus key text, then scored exactly like the real search scores
the true key text. The fraction whose T exceeds the search threshold is the
detection power.
"""
from __future__ import annotations

import json
import re

import numpy as np

from . import profile, search, text
from .paths import RESULTS

SPECS = {"B1": (520, 2906), "B3": (618, 975)}


def names_plaintext(t: str, n: int, rng) -> str | None:
    """Letters of capitalised mid-sentence words (mostly names and places)."""
    caps = re.findall(r"(?<=[a-z,;] )([A-Z][a-z]{2,})", t)
    if len(caps) < 400:
        return None
    s = rng.integers(0, max(1, len(caps) - 400))
    letters = "".join(caps[s:]).lower()
    letters = "".join(c for c in letters if "a" <= c <= "z")
    return letters[:n] if len(letters) >= n else None


def damaged_key(ws: list[str], rng, slips: int = 2) -> tuple[list[str], dict]:
    """The encoder's (mis)numbered copy of the key text."""
    start = int(rng.integers(0, 2001)) if rng.random() < 0.9 else -int(rng.integers(1, 51))
    key = ws[start:] if start >= 0 else ["xxx"] * (-start) + ws
    done = []
    for _ in range(slips):
        p = int(rng.integers(1, 2500))
        d = int(rng.integers(1, 11))
        if rng.random() < 0.5:
            key = key[:p] + key[p + d:]             # encoder skipped d words
        else:
            key = key[:p] + key[p - d:p] + key[p:]  # encoder counted d words twice
        done.append((p, d))
    return key, {"start": start, "slips": done}


def one(texts: list[tuple[str, str]], kind: str, rng, logp, slips: int = 2, min_known: float = 0.0) -> dict | None:
    n, maxn = SPECS[kind]
    tid, t = texts[rng.integers(len(texts))]
    ws = text.words(t)
    if len(ws) < maxn + 2100:
        return None
    src = texts[rng.integers(len(texts))][1]
    plain = profile._plain_passage(src, n, rng) if kind == "B1" else names_plaintext(src, n, rng)
    if plain is None:
        return None
    key, dmg = damaged_key(ws, rng, slips)
    c = profile.encrypt(plain, profile.positions_by_letter(text.letter_array(key), maxn), 0.75, rng)
    if c is None:
        return None
    c = np.array(c, np.int32)
    mis = rng.random(n) < 0.01
    c[mis] = rng.integers(1, maxn + 1, mis.sum())
    stack = np.stack([c] + [rng.permutation(c) for _ in range(search.K)])
    L = text.letter_array(ws)
    offs = np.arange(search.HEAD_OFFSETS[0], search.HEAD_OFFSETS[1] + 1)
    offs = offs[offs <= len(L) - int(c.max())]
    r = search.unit_stat(search.offset_scores(L, stack, offs, logp, min_known))
    if not r:   # every offset filtered out: the key cannot be detected
        return {"kind": kind, "condition": f"{slips} slips", "key": tid, "T": float("-inf"), "null_T": [],
                "best_offset": None, "true_start": dmg["start"], "slips": dmg["slips"], "plain": plain[:60]}
    best = int(offs[r["best_i"]])
    return {"kind": kind, "condition": f"{slips} slips", "key": tid, "T": r["T"], "null_T": r["null_T"], "best_offset": best, "true_start": dmg["start"],
            "slips": dmg["slips"], "misprints": int(mis.sum()), "plain": plain[:60],
            "decrypt": text.decode(c, L, best)[:60]}


def main(texts: list[tuple[str, str]], per_kind: int = 150, seed: int = 77, min_known: float = 0.0,
         out_name: str = "injection.json") -> list[dict]:
    """Same seed and min_known = 0 reproduce injection.json; a different min_known scores the
    identical synthetic ciphers under that filter."""
    from . import ngram
    rng = np.random.default_rng(seed)
    logp = ngram.load()
    out = []
    for kind in SPECS:
        for slips in (0, 2):
            got = 0
            while got < per_kind:
                r = one(texts, kind, rng, logp, slips, min_known)
                if r:
                    out.append(r)
                    got += 1
    (RESULTS / out_name).write_text(json.dumps(out, indent=1))
    return out
