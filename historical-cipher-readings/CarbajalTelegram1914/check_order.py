"""Check alphabetical order among the proposed readings in word-order.tsv."""

import csv
from itertools import combinations
from pathlib import Path


VOWELS = str.maketrans("áéíóúü", "aeiouu")
MODERN = list("abcdefghijklmnñopqrstuvwxyz")
TRADITIONAL = list("abc") + ["ch"] + list("defghijkl") + ["ll"] + list("mnñopqrstuvwxyz")


def letters(word, alphabet):
    word = word.casefold().translate(VOWELS)
    result = []
    while word:
        start = word[:2] if word[:2] in ("ch", "ll") and word[:2] in alphabet else word[0]
        result.append(alphabet.index(start))
        word = word[len(start):]
    return tuple(result)


def main():
    with Path(__file__).with_name("word-order.tsv").open(encoding="utf-8") as source:
        pairs = list(csv.DictReader(source, delimiter="\t"))
    for label, alphabet in (("Traditional", TRADITIONAL), ("Modern", MODERN)):
        for sources in ({"quotation"}, {"quotation", "page_counts"},
                        {"quotation", "page_counts", "routing"}):
            rows = [row for row in pairs if row["source"] in sources]
            rows.sort(key=lambda row: letters(row["code"].split()[0], alphabet))
            inversions = [
                (a["code"], b["code"]) for a, b in combinations(rows, 2)
                if letters(a["reading"], alphabet) > letters(b["reading"], alphabet)
            ]
            print(f"{label}, {len(rows)} proposed pairs: {len(inversions)} inversions")
            for left, right in inversions:
                print(f"  {left} / {right}")


if __name__ == "__main__":
    main()
