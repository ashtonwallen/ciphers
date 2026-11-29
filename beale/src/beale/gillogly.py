"""Gillogly (1980): B1 decrypted with the Declaration shows near-alphabetical runs.

Run statistic R_k: the longest window of the decryption that contains at most k
descents (a descent is a letter followed by an alphabetically earlier one).
"abfdefghiijklmmnohpp" is a 20-letter window with 2 descents (f>d, o>h).

Nulls:
  * shuffle: the same B1 numbers in random order (keeps the exact letter multiset);
  * iid: letters drawn independently from the decryption's letter frequencies,
    used for an analytic union bound.
"""
from __future__ import annotations

import json

import numpy as np

from . import ciphers, doi, text
from .paths import RESULTS

KS = (0, 1, 2)


def runs(codes: np.ndarray, k: int) -> tuple[int, int]:
    """(R_k, start) for a 1-D array of letter codes; unknown letters (-1) break runs."""
    n = len(codes)
    bad = np.zeros(n - 1, bool)
    bad |= codes[1:] < codes[:-1]
    breaks = np.flatnonzero((codes[1:] < 0) | (codes[:-1] < 0))
    desc = np.flatnonzero(bad & ~((codes[1:] < 0) | (codes[:-1] < 0)))
    # Treat unknown letters as hard breaks: k+1 descents each so no window crosses them.
    cuts = np.sort(np.concatenate([desc, np.repeat(breaks, k + 1)]))
    edges = np.concatenate([[-1], cuts, [n - 1]])
    # window between cut i and cut i+k+1 has exactly k cuts inside.
    if len(edges) <= k + 1:
        return n, 0
    lens = edges[k + 1:] - edges[:-(k + 1)]
    i = int(np.argmax(lens))
    return int(lens[i]), int(edges[i] + 1)


def count_windows(codes: np.ndarray, length: int, k: int) -> int:
    """Number of disjoint maximal windows of >= length letters with <= k descents."""
    n, cnt, i = len(codes), 0, 0
    while i < n:
        d, j = 0, i
        while j + 1 < n and codes[j + 1] >= 0 and codes[j] >= 0 and (codes[j + 1] >= codes[j] or d < k):
            d += codes[j + 1] < codes[j]
            j += 1
        if j - i + 1 >= length:
            cnt += 1
            i = j + 1
        else:
            i += 1
    return cnt


def iid_window_prob(p: np.ndarray, L: int, k: int) -> float:
    """P(a fixed window of L iid letters with distribution p has <= k descents), exact DP."""
    f = np.zeros((k + 1, 26))
    f[0] = p
    lower = np.tril(np.ones((26, 26)), -1)  # lower[b, a] = 1 if b < a
    for _ in range(L - 1):
        g = np.zeros_like(f)
        for d in range(k + 1):
            # stay (b >= a): no new descent
            g[d] += (f[d] @ (1 - lower).T) * p
            if d + 1 <= k:
                g[d + 1] += (f[d] @ lower.T) * p
        f = g
    return float(f.sum())


def analyse(name: str, cipher, letters: np.ndarray, n_shuffle: int, rng) -> dict:
    codes = np.array([letters[n - 1] if n <= len(letters) else -1 for n in cipher], dtype=np.int16)
    dec = "".join(chr(97 + c) if c >= 0 else "?" for c in codes)
    obs = {}
    for k in KS:
        r, s = runs(codes, k)
        obs[k] = {"R": r, "start": s, "window": dec[s:s + r], "numbers": list(cipher[s:s + r])}
    null = {k: np.empty(n_shuffle, np.int32) for k in KS}
    for t in range(n_shuffle):
        sh = rng.permutation(codes)
        for k in KS:
            null[k][t] = runs(sh, k)[0]
    valid = codes[codes >= 0]
    p = np.bincount(valid, minlength=26) / len(valid)
    out = {"key": name, "decoded": dec, "n_shuffle": n_shuffle, "stats": {}}
    for k in KS:
        R = obs[k]["R"]
        ge = int((null[k] >= R).sum())
        bound = min(1.0, (len(codes) - R + 1) * iid_window_prob(p, R, k))
        out["stats"][f"R{k}"] = {
            **obs[k],
            "null_mean": float(null[k].mean()), "null_p99": float(np.percentile(null[k], 99)),
            "null_max": int(null[k].max()),
            "shuffle_p": (ge + 1) / (n_shuffle + 1), "shuffle_ge": ge,
            "iid_union_bound_p": bound,
        }
    m = count_windows(codes, 10, 1)
    q = iid_window_prob(p, 10, 1)
    lam = len(codes) * q  # expected number of qualifying windows (upper bound on disjoint ones)
    from math import exp, factorial
    poisson_ge = 1 - sum(exp(-lam) * lam**j / factorial(j) for j in range(m))
    null_m = np.array([count_windows(rng.permutation(codes), 10, 1) for _ in range(min(n_shuffle, 5000))])
    out["windows_len10_k1"] = {"observed": m, "iid_expected": lam, "poisson_p_ge": poisson_ge,
                               "shuffle_mean": float(null_m.mean()), "shuffle_max": int(null_m.max()),
                               "shuffle_p": (int((null_m >= m).sum()) + 1) / (len(null_m) + 1)}
    return out


def main(n_shuffle: int = 100_000, seed: int = 1980) -> dict:
    rng = np.random.default_rng(seed)
    b1, b3, b2 = ciphers.load("B1"), ciphers.load("B3"), ciphers.load("B2", "b2fixed")
    ws, special, _ = doi.beale_key()
    keys = {
        "beale_calibrated": doi.key_letters(ws, special),
        "gutenberg_mechanical": text.letter_array(doi.gutenberg_doi()),
    }
    res = {}
    for kname, letters in keys.items():
        for cname, c in (("B1", b1), ("B3", b3), ("B2", b2)):
            r = analyse(kname, c, letters, n_shuffle if cname == "B1" else n_shuffle // 10, rng)
            res[f"{cname}|{kname}"] = r
            s = r["stats"]
            print(cname, kname, {k: (v["R"], v["window"], v["null_p99"], v["shuffle_p"], f"{v['iid_union_bound_p']:.2e}")
                                 for k, v in s.items()}, "win10k1", r["windows_len10_k1"])
    (RESULTS / "gillogly.json").write_text(json.dumps(res, indent=1))
    return res


if __name__ == "__main__":
    main()
