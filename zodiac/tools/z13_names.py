"""Z13 ("My name is -"): how many real names and English phrases fit the cipher's repeat pattern?

Under the Zodiac's homophonic system, a repeated glyph must stand for the same letter, while different glyphs
may or may not. Z13 has 13 glyphs with repeats at positions (1,12) (3,11) (5,7,9) (8,13). We count:

 1. US census names (1990 lists: ~5,500 first names, ~88,800 surnames) as FIRST+LAST and FIRST+M+LAST
    (middle initial) and FIRST+MIDDLE+LAST, total 13 letters, that satisfy the repeats ("homophonic fit").
    "Strict fit" additionally requires different glyphs to be different letters (simple substitution).
 2. Two- and three-word English phrases from the 20,000 most common words (wordfreq).
 3. Every suspect name variant we could find in the literature, fitted directly.
 4. The share of random census names that fit, weighted by how common the name is, which is the
    chance a given suspect's name would fit by luck.

Writes results/z13_names.json and prints a summary.
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

import names as _names_pkg
from wordfreq import top_n_list

sys.path.insert(0, str(Path(__file__).parent))
from ciphers import Z13, equal_groups  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
NDIR = Path(_names_pkg.__file__).parent
L = len(Z13)
GROUPS = equal_groups(Z13)
GROUP_OF = {p: gi for gi, g in enumerate(GROUPS) for p in g}


def load_census(fname, limit=None):
    out = []
    for line in open(NDIR / fname):
        parts = line.split()
        if len(parts) >= 2:
            out.append((parts[0].upper(), float(parts[1])))
    return out[:limit] if limit else out


def fits(s, strict=False):
    if len(s) != L:
        return False
    for g in GROUPS:
        if len({s[p] for p in g}) != 1:
            return False
    if strict:
        m = {}
        for t, c in zip(Z13, s):
            if m.setdefault(t, c) != c:
                return False
        if len(set(m.values())) != len(m):
            return False
    return True


def part_key(word, offset):
    """For a word occupying positions offset..offset+len-1: check groups internal to the word and return
    the letter it fixes for each group it touches (as a tuple of (group, letter)), or None if inconsistent."""
    fixed = {}
    for i, ch in enumerate(word):
        g = GROUP_OF.get(offset + i)
        if g is not None:
            if fixed.setdefault(g, ch) != ch:
                return None
    return fixed


def join_two(A, B):
    """A, B: lists of (word, weight). A at position 0, B right after. Returns list of (A+B, weight)."""
    out = []
    by_len_a = defaultdict(list)
    for w, p in A:
        if len(w) < L:
            by_len_a[len(w)].append((w, p))
    by_len_b = defaultdict(list)
    for w, p in B:
        by_len_b[len(w)].append((w, p))
    for la, aw in by_len_a.items():
        lb = L - la
        if lb not in by_len_b:
            continue
        # index B words by the letters they fix per group
        idx = defaultdict(list)
        for w, p in by_len_b[lb]:
            k = part_key(w, la)
            if k is not None:
                idx[tuple(sorted(k.items()))].append((w, p))
        for w, p in aw:
            ka = part_key(w, 0)
            if ka is None:
                continue
            for kb, lst in idx.items():
                kbd = dict(kb)
                if all(ka.get(g, kbd[g]) == kbd[g] for g in kbd):
                    for w2, p2 in lst:
                        out.append((w + w2, p * p2, (w, w2)))
    return out


def main():
    first = load_census("dist.male.first") + load_census("dist.female.first")
    fdict = {}
    for w, p in first:
        fdict[w] = fdict.get(w, 0) + p
    first = list(fdict.items())
    last = load_census("dist.all.last")
    res = {"pattern_groups_1based": [[p + 1 for p in g] for g in GROUPS]}

    # 1a FIRST+LAST
    fl = join_two(first, last)
    # total weight of all FIRST+LAST combos of length 13 (for the luck probability)
    from collections import Counter
    fw = Counter()
    for w, p in first:
        fw[len(w)] += p
    lw = Counter()
    for w, p in last:
        lw[len(w)] += p
    tot13 = sum(fw[a] * lw[L - a] for a in fw)
    ncomb13 = sum(sum(1 for w, _ in first if len(w) == a) * sum(1 for w, _ in last if len(w) == L - a)
                  for a in set(len(w) for w, _ in first))
    hit_w = sum(p for _, p, _ in fl)
    strict = [x for x in fl if fits(x[0], strict=True)]
    res["first_last"] = {
        "combinations_of_length_13": ncomb13,
        "homophonic_fits": len(fl),
        "strict_fits": len(strict),
        "share_of_combos_fitting": len(fl) / ncomb13,
        "frequency_weighted_share_fitting": hit_w / tot13,
        "top_by_commonness": [" ".join(x[2]) for x in sorted(fl, key=lambda x: -x[1])[:40]],
        "strict_top": [" ".join(x[2]) for x in sorted(strict, key=lambda x: -x[1])[:40]],
    }
    print(f"FIRST+LAST: {len(fl):,} of {ncomb13:,} 13-letter combos fit "
          f"({len(fl)/ncomb13:.2e}); weighted share {hit_w/tot13:.2e}; strict {len(strict):,}")

    # 1b FIRST + middle initial + LAST
    fm = [(w + c, p / 26) for w, p in first for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"]
    fml = join_two(fm, last)
    res["first_initial_last"] = {"homophonic_fits": len(fml),
                                 "examples": [" ".join(x[2]) for x in sorted(fml, key=lambda x: -x[1])[:25]]}
    print(f"FIRST+INITIAL+LAST: {len(fml):,} fits")

    # 1c FIRST+MIDDLE+LAST using top 1500 first names as first and middle
    top1 = sorted(first, key=lambda x: -x[1])[:1500]
    fm2 = [(a + b, p * q) for a, p in top1 for b, q in top1 if len(a) + len(b) <= L - 2]
    fmml = join_two(fm2, last)
    res["first_middle_last_top1500"] = {"homophonic_fits": len(fmml),
                                        "examples": [" ".join(x[2]) for x in sorted(fmml, key=lambda x: -x[1])[:25]]}
    print(f"FIRST+MIDDLE+LAST (top 1500 given names): {len(fmml):,} fits")

    # 2 English phrases
    words = [w.upper() for w in top_n_list("en", 20000) if w.isalpha() and w.isascii()]
    wl = [(w, 1.0) for w in words]
    two = join_two(wl, wl)
    w3 = [(a + b, 1.0) for a in words[:3000] for b in words[:3000] if len(a) + len(b) <= L - 1]
    three = join_two(w3, [(w, 1.0) for w in words[:3000]])
    res["english"] = {"two_word_fits_top20k": len(two),
                      "two_word_examples": [" ".join(x[2]) for x in two[:60]],
                      "three_word_fits_top3k": len(three),
                      "three_word_examples": [" ".join(x[2]) for x in three[:60]]}
    print(f"English: {len(two):,} two-word and {len(three):,} three-word phrases fit")

    # 3 suspects and published claims
    cand = json.loads((ROOT / "data" / "z13_candidates.json").read_text())
    rows = []
    for name, note in cand.items():
        s = "".join(ch for ch in name.upper() if ch.isalpha())
        rows.append({"name": name, "letters": len(s), "fits": fits(s), "strict": fits(s, True), "note": note})
    res["candidates"] = rows
    for r in rows:
        print(f"  {r['name']:<28} {r['letters']:>2} letters  fits={r['fits']}")
    (ROOT / "results" / "z13_names.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
