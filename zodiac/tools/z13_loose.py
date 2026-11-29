"""Z13 under looser readings: how often does a random name fit by luck?

Read literally (no errors, no transposition), Z13's repeats are a strong filter (see z13_names.py). Every
published name "solution" loosens the reading somehow. This script measures the luck rate under each loosening,
on random 13-letter census names (FIRST+LAST and FIRST+MIDDLE+LAST, sampled by how common the names are):

  exact      repeats hold exactly
  1 change   at most one position mis-enciphered (Zodiac did make encoding slips in Z408 and Z340)
  2 changes  at most two
  anagram    the 13 letters may be rearranged (any transposition): the letters must split into
             same-letter blocks of sizes 3,2,2,2 plus four singles

It also scores each suspect name / claimed solution of exactly 13 letters under each reading.
Writes results/z13_loose.json.
"""
import json
import random
import sys
from bisect import bisect
from collections import Counter
from itertools import accumulate
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from ciphers import Z13, equal_groups  # noqa: E402
from z13_names import load_census  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
GROUPS = equal_groups(Z13)
L = len(Z13)
BLOCKS = sorted((len(g) for g in GROUPS), reverse=True)  # [3,2,2,2]


def changes_needed(s):
    return sum(len(g) - max(Counter(s[p] for p in g).values()) for g in GROUPS)


def anagram_fits(s):
    """Can the letter multiset host same-letter blocks of the given sizes? (homophonic: blocks may share letters)"""
    counts = sorted(Counter(s).values(), reverse=True)

    def place(blocks, counts):
        if not blocks:
            return True
        b = blocks[0]
        for i, c in enumerate(counts):
            if c >= b:
                nc = counts[:i] + [c - b] + counts[i + 1:]
                if place(blocks[1:], nc):
                    return True
        return False

    return place(BLOCKS, counts)


def sampler(items, rng):
    words = [w for w, _ in items]
    cum = list(accumulate(p for _, p in items))
    tot = cum[-1]
    return lambda: words[bisect(cum, rng.random() * tot)]


def main(n=400000, seed=7):
    rng = random.Random(seed)
    first = load_census("dist.male.first") + load_census("dist.female.first")
    last = load_census("dist.all.last")
    sf, sl = sampler(first, rng), sampler(last, rng)
    out = {}
    for label, make in [("first_last", lambda: sf() + sl()),
                        ("first_middle_last", lambda: sf() + sf() + sl())]:
        tally = Counter()
        got = 0
        tries = 0
        while got < n:
            tries += 1
            s = make()
            if len(s) != L:
                continue
            got += 1
            c = changes_needed(s)
            tally["exact"] += c == 0
            tally["le1"] += c <= 1
            tally["le2"] += c <= 2
            tally["anagram"] += anagram_fits(s)
        out[label] = {k: v / n for k, v in tally.items()} | {"samples": n}
        print(label, {k: f"{v / n:.2e}" for k, v in tally.items()})
    cand = json.loads((ROOT / "data" / "z13_candidates.json").read_text())
    rows = []
    for name, note in cand.items():
        s = "".join(ch for ch in name.upper() if ch.isalpha())
        row = {"name": name, "letters": len(s), "note": note}
        if len(s) == L:
            row |= {"changes_needed": changes_needed(s), "anagram_fits": anagram_fits(s)}
        rows.append(row)
        print(f"  {name:<22} {len(s):>2}", {k: row[k] for k in ("changes_needed", "anagram_fits") if k in row})
    out["candidates"] = rows
    (ROOT / "results" / "z13_loose.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
