"""Step 8: cipher hypotheses. Monoalphabetic substitution and columnar transposition, hill-climbed
with English quadgram scores. Compared with null strings (initial-letter model) and with a positive control
(real English plaintext, enciphered). Writes results/cipher.json and results/fig_cipher.png.
"""
import json
import math
import os
import re
from concurrent.futures import ProcessPoolExecutor
from itertools import permutations

import numpy as np

from common import ALPHA, DATA, RESULTS, enc, load_clean_text, load_lattice, primary_string, text_ids
from plotstyle import plt, style, C1, C2, C3, INK2

N_NULL, N_POS = 100, 100
SUB_RESTARTS, TRANS_RESTARTS = 30, 20
COLS = range(2, 12)
_Q = None


def build_quadgrams():
    counts = np.zeros(26 ** 4, np.float64)
    for _, tid, _ in text_ids(["baseline"], include_baseline=True):
        x = enc(re.sub(r"[^A-Z]", "", load_clean_text(tid).upper())).astype(np.int64)
        idx = ((x[:-3] * 26 + x[1:-2]) * 26 + x[2:-1]) * 26 + x[3:]
        counts += np.bincount(idx, minlength=26 ** 4)
    tot = counts.sum()
    q = np.log10(np.where(counts > 0, counts, 0.01) / tot)
    np.save(DATA / "quadgrams.npy", q.astype(np.float32))


def qscore(x):
    x = x.astype(np.int64)
    return float(_Q[((x[:-3] * 26 + x[1:-2]) * 26 + x[2:-1]) * 26 + x[3:]].sum())


def solve_sub(ct, rng):
    best_s, best_key = -1e18, None
    for _ in range(SUB_RESTARTS):
        key = rng.permutation(26)
        s = qscore(key[ct])
        stall = 0
        while stall < 1500:
            a, b = rng.choice(26, 2, replace=False)
            key[a], key[b] = key[b], key[a]
            s2 = qscore(key[ct])
            if s2 > s:
                s, stall = s2, 0
            else:
                key[a], key[b] = key[b], key[a]
                stall += 1
        if s > best_s:
            best_s, best_key = s, key.copy()
    return best_s, "".join(ALPHA[c] for c in best_key[ct])


def col_decrypt(ct, order):
    """Inverse of columnar transposition: ciphertext was written out column by column in 'order'."""
    n, c = len(ct), len(order)
    rows = -(-n // c)
    full = n % c or c
    lens = [rows if col < full else rows - 1 for col in range(c)]
    cols, pos = {}, 0
    for col in order:
        cols[col] = ct[pos:pos + lens[col]]
        pos += lens[col]
    return np.array([cols[col][r] for r in range(rows) for col in range(c) if r < lens[col]])


def col_encrypt(pt, order):
    c = len(order)
    return np.concatenate([pt[col::c] for col in order])


def solve_trans(ct, rng):
    best_s, best_pt = -1e18, None
    for c in COLS:
        for _ in range(TRANS_RESTARTS if c > 6 else 1):
            if c <= 6 and _ == 0:  # exhaustive for small column counts
                cand = list(permutations(range(c)))
                for o in cand:
                    pt = col_decrypt(ct, list(o))
                    s = qscore(pt)
                    if s > best_s:
                        best_s, best_pt = s, pt
                continue
            order = list(rng.permutation(c))
            s = qscore(col_decrypt(ct, order))
            improved = True
            while improved:
                improved = False
                for a in range(c):
                    for b in range(a + 1, c):
                        order[a], order[b] = order[b], order[a]
                        s2 = qscore(col_decrypt(ct, order))
                        if s2 > s:
                            s, improved = s2, True
                        else:
                            order[a], order[b] = order[b], order[a]
            if s > best_s:
                best_s, best_pt = s, col_decrypt(ct, order)
    return best_s, "".join(ALPHA[c] for c in best_pt)


def _init():
    global _Q
    _Q = np.load(DATA / "quadgrams.npy")


def _job(args):
    kind, ct, seed = args
    rng = np.random.default_rng(seed)
    ct = np.array(ct)
    return (solve_sub if kind == "sub" else solve_trans)(ct, rng)


def main():
    build_quadgrams()
    _init()
    lat = load_lattice()
    code = primary_string(lat, lat["main"])
    n = len(code)
    models = np.load(DATA / "models.npz")
    rng = np.random.default_rng(1948)

    # positive-control plaintext: Lawson/Paterson prose & verse (not in the quadgram training data)
    pos_src = "".join(re.sub(r"[^A-Z]", "", load_clean_text(t).upper()) for t in ["1036", "213", "304"]
                      if (DATA / "texts" / f"{t}.txt").exists())
    if not pos_src:
        pos_src = re.sub(r"[^A-Z]", "", load_clean_text("10").upper())
    pos_x = enc(pos_src)
    starts = rng.integers(0, len(pos_x) - n, N_POS)
    plains = [pos_x[s:s + n] for s in starts]
    nulls = [rng.choice(26, n, p=models["ini"]) for _ in range(N_NULL)]

    jobs = []
    for kind in ("sub", "trans"):
        jobs.append((kind, enc(code).tolist(), 1))
        jobs += [(kind, x.tolist(), 100 + i) for i, x in enumerate(nulls)]
        for i, p in enumerate(plains):
            if kind == "sub":
                ct = rng.permutation(26)[p]
            else:
                c = int(rng.integers(2, 12))
                ct = col_encrypt(p, list(rng.permutation(c)))
            jobs.append((kind, ct.tolist(), 1000 + i))
    with ProcessPoolExecutor(max(1, (os.cpu_count() or 2) - 1), initializer=_init) as ex:
        out = list(ex.map(_job, jobs, chunksize=4))

    res = {"code": code, "plain_raw_scores": [qscore(p) for p in plains]}
    k = 0
    style()
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.4))
    for ax, kind, title in zip(axes, ("sub", "trans"), ("Substitution", "Columnar transposition")):
        real = out[k]; k += 1
        nul = out[k:k + N_NULL]; k += N_NULL
        pos = out[k:k + N_POS]; k += N_POS
        ns, ps = np.array([s for s, _ in nul]), np.array([s for s, _ in pos])
        acc = None
        if kind == "sub":
            acc = float(np.mean([np.mean(np.array(list(t)) == np.array([ALPHA[c] for c in p]))
                                 for (_, t), p in zip(pos, plains)]))
        res[kind] = {"code_score": real[0], "code_best_plaintext": real[1],
                     "null_mean": float(ns.mean()), "null_p95": float(np.percentile(ns, 95)),
                     "pct_null_below_code": float((ns < real[0]).mean() * 100),
                     "positive_mean": float(ps.mean()), "positive_p5": float(np.percentile(ps, 5)),
                     "pct_positive_below_code": float((ps < real[0]).mean() * 100),
                     "positive_char_recovery": acc,
                     "null_examples": [t for _, t in nul[:5]]}
        bins = np.linspace(min(ns.min(), ps.min(), real[0]) - 2, max(ns.max(), ps.max(), real[0]) + 2, 40)
        ax.hist(ns, bins, color=C2, alpha=0.75, label="Null: random initial-letter strings")
        ax.hist(ps, bins, color=C3, alpha=0.75, label="Positive control: enciphered English")
        ax.axvline(real[0], color=INK2, lw=2)
        ax.annotate("Code", (real[0], ax.get_ylim()[1] * 0.9), xytext=(5, 0), textcoords="offset points", color=INK2)
        ax.set_title(title, loc="left")
        ax.set_xlabel("Best quadgram log10 score after hill-climbing")
    axes[0].set_ylabel("Strings")
    axes[0].legend(frameon=False, loc="upper right", fontsize=7.5)
    fig.tight_layout()
    fig.savefig(RESULTS / "fig_cipher.png", dpi=150)
    # analytic: chance of at most as many E's as the code has, in n letters of English (relevant to transposition)
    k_e, pe = code.count("E"), float(models["let"][4])
    res["code_E_count"] = k_e
    res["p_at_most_code_E_in_44_english_letters"] = sum(math.comb(n, i) * pe ** i * (1 - pe) ** (n - i)
                                                        for i in range(k_e + 1))
    (RESULTS / "cipher.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "null_examples"}
                      for k, v in res.items() if k in ("sub", "trans")}, indent=1))


if __name__ == "__main__":
    main()
