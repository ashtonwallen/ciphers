"""Run the homophonic solver on Z13 and Z32 and compare with null ciphers.

For each cipher:
  real      the actual glyph sequence: best plaintexts from independent seeds (do they agree?)
  null      40 random glyph sequences with the same length and the same repeat-group sizes but the repeats
            placed at random positions. If the real cipher's best score sits inside the null range, the
            solver output carries no evidence of a hidden message: it is what the language model produces
            for any pattern of that shape.
Positive controls at the same lengths are in length_curve.py.

Writes results/short_solve.json. 4 worker processes.
"""
import json
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import solver  # noqa: E402
from ciphers import Z13, Z32, equal_groups  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RESTARTS, SWEEPS = 8, 300


def null_like(tokens, rng):
    n = len(tokens)
    sizes = [len(g) for g in equal_groups(tokens)]
    pos = list(range(n))
    rng.shuffle(pos)
    out = [None] * n
    k = 0
    for gi, s in enumerate(sizes):
        for _ in range(s):
            out[pos[k]] = f"g{gi}"
            k += 1
    for j, p in enumerate(pos[k:]):
        out[p] = f"u{j}"
    return out


def job(args):
    kind, name, seed = args
    tokens = {"Z13": Z13, "Z32": Z32}[name]
    if kind == "null":
        tokens = null_like(tokens, random.Random(seed))
    best, plain, top = solver.solve(tokens, restarts=RESTARTS, iters=SWEEPS, seed=seed)
    return {"kind": kind, "cipher": name, "seed": seed, "best": best, "plain": plain,
            "top": [(round(s, 2), p) for s, p in top[:5]]}


def main():
    jobs = [("real", c, s) for c in ("Z13", "Z32") for s in range(8)]
    jobs += [("null", c, 100 + s) for c in ("Z13", "Z32") for s in range(40)]
    with ProcessPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(job, jobs))
    summary = {}
    for c in ("Z13", "Z32"):
        real = [r for r in res if r["kind"] == "real" and r["cipher"] == c]
        null = sorted(r["best"] for r in res if r["kind"] == "null" and r["cipher"] == c)
        rb = max(r["best"] for r in real)
        pct = sum(x <= rb for x in null) / len(null)
        answers = sorted({r["plain"] for r in real})
        summary[c] = {"real_best": rb, "null_min": null[0], "null_median": null[len(null) // 2],
                      "null_max": null[-1], "real_percentile_in_null": pct,
                      "distinct_best_answers_over_8_seeds": len(answers), "answers": answers}
        print(c, json.dumps(summary[c], indent=1))
    (ROOT / "results" / "short_solve.json").write_text(json.dumps({"summary": summary, "runs": res}, indent=1))


if __name__ == "__main__":
    main()
