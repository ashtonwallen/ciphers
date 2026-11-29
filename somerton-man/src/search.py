"""Steps 5 and 7: corpus search of the code lattice against word-initial sequences, with matched null lattices.

Metrics are defined in results/criteria.md:
  H_contig  - all lines concatenated, best ungapped window (Hamming similarity)
  H_lines   - each line independently, best ungapped window, summed
  G_lines   - each line independently, DP alignment allowing 0-2 skipped words between letters (-0.5 each)
  A_lines   - as H_lines but each line must start at a verse-line start (verse categories only)
Each is computed for the 'main' code (L1,L3,L4,L5) and the 'full' code (+ struck L2).
Usage: python search.py [n_null]
"""
import copy
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from itertools import product

import numpy as np

from common import (ALPHA, DATA, RESULTS, load_initials, load_lattice, line_variants, load_sources, passage,
                    text_ids)

N_NULL_DEFAULT = 200
SEED = 1948
GAP_PEN = (0.0, 0.5, 1.0)  # penalty for skipping 0, 1, 2 text words before a letter

# ------------------------------------------------------------------ objects


def compile_lattice(lat, primary_only=False):
    """lattice dict -> {line_key: [(variant_name, [lut(26,bool) per slot])]}"""
    out = {}
    for k, line in lat["lines"].items():
        vs = []
        for name, slots in line_variants(line, primary_only):
            luts = []
            for s in slots:
                lut = np.zeros(26, dtype=bool)
                lut[[ord(c) - 65 for c in s]] = True
                luts.append(lut)
            vs.append((name, luts))
        out[k] = vs
    return out


def null_lattice(lat, p, rng):
    """Matched null: same line lengths, same number of alternatives per slot, same X/deletion structure."""
    nl = copy.deepcopy(lat)
    for k, line in nl["lines"].items():
        new = []
        for s in line["slots"]:
            letters = [ALPHA[rng.choice(26, p=p)]]
            while len(letters) < len(s):
                c = ALPHA[rng.choice(26, p=p)]
                if c not in letters:
                    letters.append(c)
            new.append(letters)
        line["slots"] = new
        if line.get("x_variants"):
            y = ALPHA[rng.choice(26, p=p)]
            line["x_variants"] = {n: (None if v is None else [v[0], [y]]) for n, v in line["x_variants"].items()}
    return nl


# ------------------------------------------------------------------ scoring


def hamming_track(T, luts):
    n = len(luts)
    L = len(T) - n + 1
    if L <= 0:
        return np.zeros(0, np.int16)
    acc = np.zeros(L, np.int16)
    for i, lut in enumerate(luts):
        acc += lut[T[i:i + L]]
    return acc


def gapped_track(T, luts):
    S = luts[0][T].astype(np.float32)
    for lut in luts[1:]:
        best = np.full_like(S, -1e9)
        for d, pen in enumerate(GAP_PEN, start=1):
            best[d:] = np.maximum(best[d:], S[:-d] - pen)
        S = best + lut[T]
    return S


def score_text(T, ls, obj, keys_main, keys_full, verse, want_pos=False):
    """Return metrics dict (and best positions if want_pos)."""
    m, pos = {}, {}
    tracks = {}
    for k, variants in obj.items():
        bestH, bestG, bestA = -1, -1e9, -1
        for name, luts in variants:
            h = hamming_track(T, luts)
            tracks[(k, name)] = h
            if len(h) == 0:
                continue
            i = int(h.argmax())
            if h[i] > bestH:
                bestH, pos[("H", k)] = int(h[i]), (i, len(luts), name)
            g = gapped_track(T, luts)
            j = int(g.argmax())
            if g[j] > bestG:
                bestG, pos[("G", k)] = float(g[j]), (j, len(luts), name)
            if verse:
                hs = np.where(ls[:len(h)], h, -1)
                a = int(hs.argmax())
                if hs[a] > bestA:
                    bestA, pos[("A", k)] = int(hs[a]), (a, len(luts), name)
        m[f"H_{k}"], m[f"G_{k}"] = bestH, bestG
        if verse:
            m[f"A_{k}"] = bestA
    for tag, keys in (("main", keys_main), ("full", keys_full)):
        m[f"H_lines_{tag}"] = sum(m[f"H_{k}"] for k in keys)
        m[f"G_lines_{tag}"] = sum(m[f"G_{k}"] for k in keys)
        if verse:
            m[f"A_lines_{tag}"] = sum(m[f"A_{k}"] for k in keys)
        best, bpos = -1, None
        for combo in product(*[[n for n, _ in obj[k]] for k in keys]):
            arrs = [tracks[(k, n)] for k, n in zip(keys, combo)]
            lens = [len(next(l for nn, l in obj[k] if nn == n)) for k, n in zip(keys, combo)]
            total_len = sum(lens)
            L = len(T) - total_len + 1
            if L <= 0:
                continue
            acc = np.zeros(L, np.int16)
            off = 0
            for a, ln in zip(arrs, lens):
                acc += a[off:off + L]
                off += ln
            i = int(acc.argmax())
            if acc[i] > best:
                best, bpos = int(acc[i]), (i, total_len, "+".join(combo))
        m[f"H_contig_{tag}"] = best
        pos[("C", tag)] = bpos
    return (m, pos) if want_pos else m


# ------------------------------------------------------------------ workers

_TEXTS = None


def _init_worker(text_list):
    global _TEXTS
    _TEXTS = [(tid, cat, *load_initials(tid)[::2], verse) for tid, cat, verse in text_list]


def _score_all(args):
    obj, keys_main, keys_full = args
    return [score_text(T, ls, obj, keys_main, keys_full, verse) for tid, cat, T, ls, verse in _TEXTS]


def main():
    n_null = int(sys.argv[1]) if len(sys.argv) > 1 else N_NULL_DEFAULT
    lat = load_lattice()
    p_ini = np.load(DATA / "models.npz")["ini"]
    verse_cats = set(load_sources()["verse_categories"])
    texts = [(tid, cat, cat in verse_cats) for cat, tid, _ in text_ids()]
    labels = {tid: lab for _, tid, lab in text_ids()}
    keys_main, keys_full = lat["main"], lat["full"]

    rng = np.random.default_rng(SEED)
    null_lats = [null_lattice(lat, p_ini, rng) for _ in range(n_null)]
    jobs = [(compile_lattice(lat), keys_main, keys_full), (compile_lattice(lat, True), keys_main, keys_full)]
    for nl in null_lats:
        jobs += [(compile_lattice(nl), keys_main, keys_full), (compile_lattice(nl, True), keys_main, keys_full)]

    t0 = time.time()
    workers = max(1, (os.cpu_count() or 2) - 1)
    with ProcessPoolExecutor(workers, initializer=_init_worker, initargs=(texts,)) as ex:
        out = []
        for i, r in enumerate(ex.map(_score_all, jobs, chunksize=2)):
            out.append(r)
            if i % 20 == 0:
                print(f"  scored {i + 1}/{len(jobs)} objects  ({time.time() - t0:.0f}s)", flush=True)

    real, real_p = out[0], out[1]
    nulls, nulls_p = out[2::2], out[3::2]
    metrics = sorted({k for r in real for k in r})

    # real best positions, for showing passages
    _init_worker(texts)
    real_pos = [score_text(T, ls, jobs[0][0], keys_main, keys_full, verse, True)[1]
                for tid, cat, T, ls, verse in _TEXTS]

    res = {"n_null": n_null, "texts": {}, "familywise": {}}
    for reading, R, NUL in (("lattice", real, nulls), ("primary", real_p, nulls_p)):
        fw = {}
        for met in metrics:
            idx = [i for i, r in enumerate(R) if met in r]
            if not idx:
                continue
            x = np.array([R[i][met] for i in idx], float)
            X = np.array([[N[i][met] for i in idx] for N in NUL], float)  # n_null x texts
            mu, sd = X.mean(0), X.std(0, ddof=1)
            sd = np.where(sd < 1e-9, 1e-9, sd)
            z = (x - mu) / sd
            p = (1 + (X >= x).sum(0)) / (n_null + 1)
            # leave-one-out z for each null
            s1, s2, n = X.sum(0), (X ** 2).sum(0), n_null
            mu_l = (s1 - X) / (n - 1)
            var_l = (s2 - X ** 2 - (n - 1) * mu_l ** 2) / (n - 2)
            z_l = (X - mu_l) / np.sqrt(np.maximum(var_l, 1e-18))
            zmax_null = z_l.max(1)
            zmax = z.max()
            fw[met] = {"zmax": float(zmax), "argmax_text": texts[idx[int(z.argmax())]][0],
                       "fw_p": float((1 + (zmax_null >= zmax).sum()) / (n_null + 1)),
                       "null_zmax_p95": float(np.percentile(zmax_null, 95)),
                       "null_zmax_p99": float(np.percentile(zmax_null, 99))}
            for j, i in enumerate(idx):
                tid = texts[i][0]
                d = res["texts"].setdefault(tid, {"category": texts[i][1], "label": labels[tid],
                                                  "words": int(len(load_initials(tid)[0])), "lattice": {}, "primary": {}})
                d[reading][met] = {"score": float(x[j]), "null_mean": float(mu[j]), "null_sd": float(sd[j]),
                                   "null_max": float(X[:, j].max()), "z": float(z[j]), "p": float(p[j])}
        res["familywise"][reading] = fw

    # passages for each text's best hits (real lattice)
    for (tid, cat, verse), pos in zip(texts, real_pos):
        hits = {}
        for (kind, k), v in pos.items():
            if v is None:
                continue
            i, n, var = v
            if kind == "G":  # i is the end position; show a slightly wider window
                start, nw = max(0, i - int(n * 1.5)), int(n * 1.5) + 1
            else:
                start, nw = i, n
            hits[f"{kind}_{k}"] = {"word_index": start, "variant": var, "text": passage(tid, start, nw)[:400]}
        res["texts"][tid]["best_passages"] = hits
    (RESULTS / "search_results.json").write_text(json.dumps(res, indent=1))
    print(f"done in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
