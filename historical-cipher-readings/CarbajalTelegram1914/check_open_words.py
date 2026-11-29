"""Test open CEHM readings using alphabetical bounds and unordered HTRC counts."""

import bz2
import csv
import json
import unicodedata
from bisect import bisect_left
from collections import Counter
from pathlib import Path

from check_order import TRADITIONAL, letters
from check_memoir import DATA, MEMOIR_ID


ROOT = Path(__file__).resolve().parent
SPANISH = set("abcdefghijklmnñopqrstuvwxyzáéíóúü")
OPEN = ("aojar", "dulixio", "escandalara", "livido", "posesional", "socavon")
QUOTE_WORDS = ("en", "su", "lugar", "el")
TIERS = (("quotation",), ("quotation", "page_counts"))


def sort_key(word):
    return letters(word, TRADITIONAL)


def clean(token):
    token = unicodedata.normalize("NFC", token.casefold())
    return token.strip(".,-‐‑–—:;!?¡¿'’‘“”\"()[]")


def index_pages():
    with bz2.open(DATA / f"{MEMOIR_ID}.json.bz2", "rt", encoding="utf-8") as src:
        book = json.load(src)
    if book["htid"] != MEMOIR_ID:
        raise ValueError("Unexpected HTRC volume")
    counts = {}
    for page in book["features"]["pages"]:
        tokens = (page.get("body") or {}).get("tokenPosCount", {})
        words = Counter()
        for token, tags in tokens.items():
            words[clean(token)] += sum(tags.values())
        if words:
            counts[int(page["seq"])] = words
    return counts


def interval(rows, code):
    keys = [sort_key(row["code"].split()[0]) for row in rows]
    pos = bisect_left(keys, sort_key(code))
    if not 0 < pos < len(rows) or keys[pos] == sort_key(code):
        raise ValueError(f"{code} needs two distinct flanking anchors")
    return rows[pos - 1]["reading"], rows[pos]["reading"]


def inside(word, low, high):
    return sort_key(low) < sort_key(word) < sort_key(high)


def main():
    with (ROOT / "word-order.tsv").open(encoding="utf-8") as source:
        anchors = list(csv.DictReader(source, delimiter="\t"))
    # Keep this a check against the original 13/25-anchor table if new
    # candidates are subsequently promoted to the project's alignment.
    anchors = [r for r in anchors if r["code"].split()[0] not in OPEN]
    pages = index_pages()
    counts = pages[190]
    vocab = {w for w in counts if w and set(w) <= SPANISH}
    print(f"Volume {MEMOIR_ID}, {len(pages)} indexed body pages; target scan 190 / p. 160")
    for sources in TIERS:
        rows = sorted((r for r in anchors if r["source"] in sources),
                      key=lambda r: sort_key(r["code"].split()[0]))
        print(f"\n{len(rows)} anchors: {', '.join(sources)}")
        for code in OPEN:
            low, high = interval(rows, code)
            candidates = sorted((w for w in vocab if inside(w, low, high)),
                                key=lambda w: (sort_key(w), w))
            print(f"  {code:12} ({low}, {high}): {len(candidates)} word forms")
            if len(sources) == 2 and len(candidates) <= 6:
                print("    " + ", ".join(f"{w}={counts[w]}" for w in candidates))
            if code in ("socavon", "livido"):
                fits = [w for w in QUOTE_WORDS if inside(w, low, high)]
                print("    substitution clause in Taibo, words fitting this interval:", fits)

    print("\nControl counts on target page / pages containing the word in whole volume")
    for w in ("el", "él", "su", "lugar", "aprobación", "expresa", "federal", "incondicional",
              "especial", "escrita", "explícita", "favorable", "espontánea", "presidente",
              "presidencial", "presidenciales", "primarias"):
        print(f"  {w:16} {counts[w]:2} / {sum(c[w] > 0 for c in pages.values())}")
    pair_count = sum(c["su"] > 0 and c["lugar"] > 0 for c in pages.values())
    print(f"  su AND lugar occur on {pair_count} indexed pages, with no positional test")
    for w in ("presidenciales", "primarias"):
        splits = [(w[:i], w[i:]) for i in range(2, len(w) - 1)
                  if counts[w[:i]] and counts[w[i:]]]
        print(f"  {w}: two exact fragments (at least 2 letters each) on target page: {splits}")


if __name__ == "__main__":
    main()
