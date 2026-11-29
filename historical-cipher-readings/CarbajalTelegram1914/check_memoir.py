"""Compare the earlier telegram readings with published page-level word counts."""

import argparse
import bz2
import json
import unicodedata
from collections import Counter
from pathlib import Path


DATA = Path(__file__).with_name("data")
MEMOIR_ID = "mdp.39015051122920"
GROUPS = {
    "passage anchors": ("sostenerlo", "convoque", "dificultades", "desinteresadamente"),
    "command": ("mando", "supremo", "ejército"),
    "transfer of power": ("poder", "electo"),
    "generals in command": ("principales", "generales", "armas"),
    "combined middle passage": ("mando", "supremo", "ejército", "poder", "electo",
                                "principales", "generales", "armas"),
    "two groups of people": ("militares", "civiles"),
    "closing pledge": ("respetar", "vida", "militares", "civiles"),
}


def normalize(word):
    letters = unicodedata.normalize("NFD", word.casefold())
    return "".join(c for c in letters if not unicodedata.combining(c)).strip(".,:;!?¡¿'’“”")


def body_counts(page):
    counts = Counter()
    for word, tags in (page.get("body") or {}).get("tokenPosCount", {}).items():
        counts[normalize(word)] += sum(tags.values())
    return counts


def compare_amaya():
    terms = "Aguirre Benavides Villa Carbajal Carranza Ángeles emisario telegrama presidencia elecciones general".split()
    for volume, first_scan in (("mdp.39015019044000", 40), ("txu.059173022896809", 42)):
        with bz2.open(DATA / f"{volume}.json.bz2", "rt", encoding="utf-8") as source:
            book = json.load(source)
        if book["htid"] != volume:
            raise ValueError(f"Unexpected volume in the data file for {volume}")
        for page in book["features"]["pages"]:
            scan = int(page["seq"])
            if scan in (first_scan, first_scan + 1):
                counts = body_counts(page)
                hits = [word for word in terms if counts[normalize(word)]]
                print(f"Amaya {volume}, scan {scan}, p. {34 + scan - first_scan}: {', '.join(hits)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("features", nargs="?", type=Path, default=DATA / f"{MEMOIR_ID}.json.bz2",
                        help="memoir's HTRC Extracted Features 2.5 .json.bz2 file")
    parser.add_argument("--amaya", action="store_true", help="also locate the account in two scans of Amaya")
    args = parser.parse_args()
    with bz2.open(args.features, "rt", encoding="utf-8") as source:
        book = json.load(source)
    if book["htid"] != MEMOIR_ID:
        parser.error("Expected the University of Michigan copy of Aguirre Benavides's memoir.")

    terms = (
        "convoque elecciones dificultades desinteresadamente sostenerlo poder electo "
        "mando supremo ejército aprobación principales generales armas presidenciales "
        "compromete comprometía respetar vida vidas militares civiles ciudadanos"
    ).split()
    pages = book["features"]["pages"]
    counts_by_scan = {}
    for page in pages:
        sequence = int(page["seq"])
        counts = body_counts(page)
        if counts:
            counts_by_scan[sequence] = counts

    print(f"{len(pages)} scan records, {len(counts_by_scan)} with indexed body words")
    for label, group in GROUPS.items():
        words = tuple(map(normalize, group))
        hits = [scan for scan, counts in counts_by_scan.items() if all(counts[w] for w in words)]
        print(f"{label}: {len(hits)} matching scans: {', '.join(map(str, hits))}")

    for sequence in (190, 193):
        print(f"Scan {sequence}")
        counts = counts_by_scan[sequence]
        for term in terms:
            print(f"  {term:20} {counts[normalize(term)]}")
    if args.amaya:
        compare_amaya()


if __name__ == "__main__":
    main()
