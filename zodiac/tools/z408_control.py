"""Positive control: can the same solver crack the real Z408 (408 glyphs, 54 distinct) from scratch?

Four independent runs (one per worker), each a single heat-bath anneal. Reports letter accuracy against
Zodiac's own plaintext and whether the solution scores above the truth. Writes results/z408_control.json.
"""
import json
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import solver  # noqa: E402
from ciphers import Z408_CT, Z408_PT  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SWEEPS = 4000


def run(seed):
    prob = solver.Problem(list(Z408_CT))
    s, k = solver.gibbs(prob, random.Random(seed), sweeps=SWEEPS)
    p = prob.plain(k)
    return {"seed": seed, "fitness": s, "acc": sum(a == b for a, b in zip(p, Z408_PT)) / len(p), "plain": p}


def main():
    prob = solver.Problem(list(Z408_CT))
    tk = [solver.ALPHA.index(Z408_PT[prob.tokens.index(s)]) for s in prob.syms]
    truth = solver.fitness(prob, tk)
    with ProcessPoolExecutor(max_workers=4) as ex:
        res = list(ex.map(run, range(4)))
    for r in res:
        print(f"seed {r['seed']}: acc {r['acc']:.2f}  fit {r['fitness']:.1f} (truth {truth:.1f})  {r['plain'][:60]}")
    (ROOT / "results" / "z408_control.json").write_text(json.dumps({"truth_fitness": truth, "sweeps": SWEEPS,
                                                                    "runs": res}, indent=1))


if __name__ == "__main__":
    main()
