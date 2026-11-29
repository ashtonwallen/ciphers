"""Profile statistics of B1, B2, B3 versus simulated genuine book ciphers.

Simulated ciphers: English plaintext (a random passage of a corpus text) encrypted
with a different random corpus text as key, numbers limited to the same maximum as
the cipher being imitated (B1: 2906, B3: 975, B2: 1005). Two encoder models:
  uniform: each letter gets a uniformly random word (<= max) starting with it;
  reuse:   with probability rho re-use a number already used for that letter,
           otherwise pick uniformly. rho is calibrated so that encrypting the B2
           plaintext with Beale's Declaration reproduces B2's distinct-number ratio.
  matched: re-use with probability rho and pick new words with weight
           exp(-position / lam), with (rho, lam) fitted so the simulated ciphers
           have the real cipher's own median number and distinct ratio. Only the
           remaining statistics are then informative.
"""
from __future__ import annotations

import json
from collections import Counter

import numpy as np

from . import ciphers, doi, text
from .paths import RESULTS


def stats(c) -> dict:
    c = np.asarray(c)
    n = len(c)
    cnt = Counter(c.tolist())
    inc = c[1:] > c[:-1]
    # maximal strictly increasing runs
    runs, r = [], 1
    for b in inc:
        if b:
            r += 1
        else:
            runs.append(r)
            r = 1
    runs.append(r)
    runs = np.array(runs)
    big = Counter(zip(c[:-1].tolist(), c[1:].tolist()))
    tri = Counter(zip(c[:-2].tolist(), c[1:-1].tolist(), c[2:].tolist()))
    ld = np.bincount(c % 10, minlength=10)
    exp = n / 10
    return {
        "n": n, "max": int(c.max()), "median": float(np.median(c)),
        "distinct_ratio": len(cnt) / n,
        "used_once_frac": sum(1 for v in cnt.values() if v == 1) / len(cnt),
        "top_count": max(cnt.values()),
        "frac_increasing_pairs": float(inc.mean()),
        "inc_runs_ge4": int((runs >= 4).sum()),
        "inc_runs_ge5": int((runs >= 5).sum()),
        "longest_inc_run": int(runs.max()),
        "repeated_bigrams": sum(1 for v in big.values() if v >= 2),
        "repeated_trigrams": sum(1 for v in tri.values() if v >= 2),
        "lastdigit_chi2": float(((ld - exp) ** 2 / exp).sum()),
    }


def positions_by_letter(letters: np.ndarray, maxn: int) -> list[np.ndarray]:
    lim = letters[:maxn]
    return [np.flatnonzero(lim == k) + 1 for k in range(26)]


def encrypt(plain: str, pos: list[np.ndarray], rho: float, rng, lam: float | None = None) -> list[int] | None:
    used: list[list[int]] = [[] for _ in range(26)]
    cdf = None
    if lam is not None:
        cdf = [np.cumsum(np.exp(-p / lam)) if len(p) else p for p in pos]
    out = []
    for ch in plain:
        k = ord(ch) - 97
        if len(pos[k]) == 0:
            return None
        if used[k] and rng.random() < rho:
            n = used[k][rng.integers(len(used[k]))]
        else:
            if cdf is None:
                n = int(pos[k][rng.integers(len(pos[k]))])
            else:
                n = int(pos[k][min(np.searchsorted(cdf[k], rng.random() * cdf[k][-1]), len(pos[k]) - 1)])
            used[k].append(n)
        out.append(n)
    return out


def calibrate_rho(rng, grid=np.round(np.arange(0, 0.96, 0.05), 2), reps: int = 50) -> dict:
    ws, special, _ = doi.beale_key()
    pos = positions_by_letter(doi.key_letters(ws, special), 1005)
    plain = ciphers.b2_plaintext()
    target = stats(ciphers.load("B2", "b2fixed"))["distinct_ratio"]
    table = {}
    for rho in grid:
        vals = [stats(encrypt(plain, pos, rho, rng))["distinct_ratio"] for _ in range(reps)]
        table[float(rho)] = float(np.mean(vals))
    best = min(table, key=lambda r: abs(table[r] - target))
    return {"target_distinct_ratio": target, "table": table, "rho": best}


def _plain_passage(t: str, n: int, rng) -> str | None:
    letters = "".join(ch for ch in t.lower() if "a" <= ch <= "z")
    if len(letters) < n + 2000:
        return None
    s = rng.integers(1000, len(letters) - n - 1000)
    return letters[s:s + n]


def key_arrays(texts: list[str], minlen: int) -> list[np.ndarray]:
    keys = []
    for t in texts:
        ws = text.words(t)
        if len(ws) >= minlen + 500:
            keys.append(text.letter_array(ws[200:]))  # skip front matter
    return keys


def simulate(keys: list[np.ndarray], texts: list[str], n: int, maxn: int, rho: float, sims: int, rng,
             lam: float | None = None) -> list[dict]:
    out = []
    while len(out) < sims:
        key = keys[rng.integers(len(keys))]
        plain = _plain_passage(texts[rng.integers(len(texts))], n, rng)
        if plain is None:
            continue
        c = encrypt(plain, positions_by_letter(key, maxn), rho, rng, lam)
        if c is not None:
            out.append(stats(c))
    return out


def fit_matched(keys, texts, target: dict, rng, reps: int = 15) -> dict:
    """Grid-fit (rho, lam) to the cipher's own median and distinct ratio."""
    best = None
    for lam in (25, 50, 100, 150, 250, 400, 700, 1200):
        for rho in (0.0, 0.15, 0.3, 0.45, 0.6, 0.75):
            sim = simulate(keys, texts, target["n"], target["max"], rho, reps, rng, lam)
            med = np.mean([x["median"] for x in sim])
            dr = np.mean([x["distinct_ratio"] for x in sim])
            err = abs(np.log(med / target["median"])) + abs(dr - target["distinct_ratio"]) / 0.05
            if best is None or err < best["err"]:
                best = {"lam": lam, "rho": rho, "median": med, "distinct_ratio": dr, "err": float(err)}
    return best


def main(texts: list[str], sims: int = 1000, seed: int = 5) -> dict:
    rng = np.random.default_rng(seed)
    cal = calibrate_rho(rng)
    real = {"B1": stats(ciphers.load("B1")), "B2": stats(ciphers.load("B2", "b2fixed")),
            "B3": stats(ciphers.load("B3"))}
    res = {"calibration": cal, "real": real, "comparison": {}, "matched_fit": {}}
    allkeys = key_arrays(texts, 0)  # tokenise once; filter by length per cipher
    keys = {m: [k for k in allkeys if len(k) >= m + 300] for m in {s["max"] for s in real.values()}}
    for name, s in real.items():
        fit = fit_matched(keys[s["max"]], texts, s, rng)
        res["matched_fit"][name] = fit
        for model, rho, lam in (("uniform", 0.0, None), ("reuse", cal["rho"], None),
                                ("matched", fit["rho"], fit["lam"])):
            sim = simulate(keys[s["max"]], texts, s["n"], s["max"], rho, sims, rng, lam)
            comp = {}
            for k, v in s.items():
                if k in ("n", "max"):
                    continue
                arr = np.array([x[k] for x in sim], float)
                comp[k] = {"value": v, "sim_mean": float(arr.mean()), "sim_sd": float(arr.std()),
                           "sim_p2.5": float(np.percentile(arr, 2.5)), "sim_p97.5": float(np.percentile(arr, 97.5)),
                           "percentile": float((arr < v).mean() * 100 + (arr == v).mean() * 50)}
            res["comparison"][f"{name}|{model}"] = comp
    (RESULTS / "profile.json").write_text(json.dumps(res, indent=1))
    return res
