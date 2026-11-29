"""How long must a Zodiac-style homophonic cipher be before an n-gram solver can recover it?

Positive controls: windows of Zodiac's own solved plaintext (Z408 + Z340), enciphered with a fresh random
homophonic key shaped like Z408's (54 symbols, homophones roughly proportional to letter frequency).
For each length we solve with the same solver used on Z13/Z32 and record the share of letters recovered.
We also check whether the solver's answer scores higher than the true plaintext: if it does, the scoring
function itself cannot tell the truth from noise at that length, and no amount of search will help.

Usage: uv run python tools/length_curve.py [--beta B] [--trials N]   (4 worker processes)
Writes results/length_curve.json.
"""
import argparse
import json
import random
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import solver
from zodiac_plain import BOTH

ROOT = Path(__file__).resolve().parents[1]
FREQ = solver.P1


def zodiac_like_key(rng, nsym=54):
    """Homophone counts per letter ~ proportional to frequency, at least 1 each, total nsym."""
    counts = [1] * 26
    extra = nsym - 26
    for _ in range(extra):
        # give the next homophone to the letter with the highest frequency per existing homophone
        i = max(range(26), key=lambda k: FREQ[k] / counts[k])
        counts[i] += 1
    homs = {}
    n = 0
    for i, c in enumerate(solver.ALPHA):
        homs[c] = [f"s{n + j}" for j in range(counts[i])]
        n += counts[i]
    return homs


def encipher(pt, homs, rng):
    # Zodiac tended to cycle homophones; random choice is the harder, more generic case
    return [rng.choice(homs[c]) for c in pt]


def trial(args):
    length, seed, beta, restarts, iters = args
    rng = random.Random(seed)
    start = rng.randrange(0, len(BOTH) - length)
    pt = BOTH[start:start + length]
    ct = encipher(pt, zodiac_like_key(rng), rng)
    best, plain, _ = solver.solve(ct, restarts=restarts, iters=iters, seed=seed, beta=beta)
    prob = solver.Problem(ct)
    tk = [solver.ALPHA.index(pt[prob.tokens.index(s)]) for s in prob.syms]
    true_fit = solver.fitness(prob, tk, beta)
    acc = sum(a == b for a, b in zip(plain, pt)) / length
    return {"length": length, "seed": seed, "symbols": len(set(ct)), "acc": acc,
            "solver_fit": best, "true_fit": true_fit, "solver_beats_truth": best > true_fit + 1e-9,
            "pt": pt, "solved": plain}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--beta", type=float, default=None)
    ap.add_argument("--trials", type=int, default=12)
    ap.add_argument("--lengths", default="13,32,69,100,150,200,340")
    ap.add_argument("--restarts", type=int, default=6)
    ap.add_argument("--iters", type=int, default=600, help="annealing sweeps per restart")
    ap.add_argument("--out", default="results/length_curve.json")
    a = ap.parse_args()
    beta = solver.BETA if a.beta is None else a.beta
    lengths = [int(x) for x in a.lengths.split(",")]
    jobs = [(L, 1000 * L + t, beta, a.restarts, a.iters) for L in lengths for t in range(a.trials)]
    with ProcessPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(trial, jobs))
    summary = []
    for L in lengths:
        r = [x for x in res if x["length"] == L]
        s = {"length": L, "mean_symbols": sum(x["symbols"] for x in r) / len(r),
             "mean_acc": sum(x["acc"] for x in r) / len(r),
             "share_acc_ge_80": sum(x["acc"] >= 0.8 for x in r) / len(r),
             "share_solver_beats_truth": sum(x["solver_beats_truth"] for x in r) / len(r)}
        summary.append(s)
        print(f"L={L:4d} sym={s['mean_symbols']:5.1f} acc={s['mean_acc']:.2f} "
              f">=80%: {s['share_acc_ge_80']:.2f}  solver>truth: {s['share_solver_beats_truth']:.2f}")
    out = ROOT / a.out
    out.write_text(json.dumps({"beta": beta, "restarts": a.restarts, "iters": a.iters,
                               "summary": summary, "trials": res}, indent=1))


if __name__ == "__main__":
    main()
