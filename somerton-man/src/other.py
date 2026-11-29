"""Step 8 (non-text hypotheses): documented mnemonic letter sequences and notation conventions.

Each sequence is compared with every code line (longest run of consecutive agreements at any offset, over the lattice)
and with a null of 2000 random initial-letter strings of the same lengths. The lists are hand-built and
short, so a non-match here is weak evidence. Writes results/other.json.
"""
import json

import numpy as np

from common import ALPHA, DATA, RESULTS, load_lattice

# letter sequences of mnemonics/conventions in documented use before 1948 (the letters, not the phrases)
SEQUENCES = {
    "Resistor colour code (RMA, 1920s)": "BBROYGBVGW",
    "Spectrum / rainbow (ROYGBIV)": "ROYGBIV",
    "Planets in order (9, after 1930)": "MVEMJSUNP",
    "Treble staff lines (Every Good Boy...)": "EGBDF",
    "Treble staff spaces": "FACE",
    "Order of sharps": "FCGDAEB",
    "Order of flats": "BEADGCF",
    "Cranial nerves (On Old Olympus...)": "OOOTTAFVGVAH",
    "Taxonomic ranks": "KPCOFGS",
    "Great Lakes (HOMES)": "HOMES",
    "Reactance (ELI the ICE man)": "ELIICE",
    "Navigation buoyage (Red Right Returning)": "RRR",
    "Phonetic alphabet RAF 1924-42 (Ace Beer Charlie...)": "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    "Cardinal compass points clockwise": "NESW",
    "Thirty-two compass points (initial letters)": "NNNNNNEEEEEEESSSSSSSSSSSWWWWWWWWWN",
    "Notes of the major scale (sol-fa)": "DRMFSLTD",
}

# structural notes on notation conventions (what each would require vs what the code contains)
STRUCTURAL = {
    "Horse-racing bet notation": "Contemporary SP/tote records and bookmakers' tickets give stakes and odds as numerals "
        "(e.g. 5/2, 10/-) and race/horse numbers as digits. The code has no digits, fractions or currency marks. "
        "An all-letter scheme (horse-name initials) cannot be tested without a 1948 race card corpus, which is not "
        "available as open data.",
    "Telegraphic codes (commercial code books, Q-codes)": "Commercial code words are pronounceable 5-letter groups "
        "(e.g. ABC/Bentley's) and Q-codes are 3-letter groups starting with Q. The code's lines are 6-13 letters "
        "with no fixed grouping. Its single Q is followed by C, which is not a valid Q-code start (QA-QU). Neither fits.",
    "Nautical shorthand (signal flags, log abbreviations)": "International Code signal hoists are 1-4 letter groups. "
        "Log abbreviations mix letters and numbers (courses, bearings). No grouping or numerals are present.",
}


def lattice_lines(lat):
    out = {}
    for k, line in lat["lines"].items():
        out[k] = [set(s) for s in line["slots"]]
    return out


def best_overlap(seq, slots):
    """Longest run of consecutive agreements between seq and the slots at any relative offset."""
    best = 0
    n, m = len(seq), len(slots)
    for off in range(-n + 1, m):
        run = 0
        for i in range(n):
            j = off + i
            if 0 <= j < m and seq[i] in slots[j]:
                run += 1
                best = max(best, run)
            else:
                run = 0
    return best


def main():
    lat = load_lattice()
    lines = lattice_lines(lat)
    concat = [s for k in lat["full"] for s in lines[k]]
    p = np.load(DATA / "models.npz")["ini"]
    rng = np.random.default_rng(1948)
    res = {"sequences": {}, "structural": STRUCTURAL}
    for name, seq in SEQUENCES.items():
        real = max(best_overlap(seq, concat), *(best_overlap(seq, sl) for sl in lines.values()))
        null = []
        for _ in range(2000):
            fake = ["".join(ALPHA[c] for c in rng.choice(26, len(sl), p=p)) for sl in lines.values()]
            fl = [[{c} for c in f] for f in fake]
            null.append(max(best_overlap(seq, [s for f in fl for s in f]), *(best_overlap(seq, f) for f in fl)))
        null = np.array(null)
        res["sequences"][name] = {"letters": seq, "longest_run_matched": real,
                                  "p_null_ge": float((null >= real).mean()), "null_mean": float(null.mean())}
    (RESULTS / "other.json").write_text(json.dumps(res, indent=1))
    for k, v in res["sequences"].items():
        print(f"{k:55s} run={v['longest_run_matched']}  p={v['p_null_ge']:.3f}")


if __name__ == "__main__":
    main()
