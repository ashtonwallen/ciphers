"""Compare the published November 27 readings with the archival witnesses.

All inputs are in this directory. Python 3.10 or newer, standard library.
The numbers describe matching letters in the two transcriptions.
"""

import difflib
import json
import random
import re
import unicodedata
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def read(name):
    return (ROOT / name).read_text(encoding="utf-8-sig")


def letters(text):
    text = unicodedata.normalize("NFKD", text.casefold().replace("œ", "oe"))
    return re.sub("[^a-z]", "", text)


def labeled(name):
    return [(m[1], m[2]) for line in read(name).splitlines()
            if (m := re.match(r"^(\d{3}[LR]\.?\d{2})\s+(.+)", line))]


def plain(rows):
    text = " ".join(row for _, row in rows)
    text = re.sub(r"\[del:[^\]]*\]|\[\?\]", "", text)
    text = re.sub(r"(?:\[ins:([^\]]*)\]|\{ins:([^}]*)\})",
                  lambda m: m[1] or m[2] or "", text)
    return letters(text)


def key(name):
    return {number: letters(values[0]) for number, values in json.loads(read(name)).items()}


def compare(observed, reference):
    blocks = difflib.SequenceMatcher(None, observed, reference, autojunk=False).get_matching_blocks()
    kept = [block for block in blocks if block.size >= 5]
    return sum(block.size for block in kept)


def cipher():
    numbers = []
    for _, row in labeled("cipher-104.txt"):
        row = re.sub(r"\[del:[^\]]+\]", "", row)
        numbers.extend(re.findall(r"\d+\??", row))
    return numbers


def decode(numbers, mapping):
    return "".join(mapping.get(number, "#") for number in numbers)


def swedish_run(windows, clear, mapping):
    # Each window is a separate physical sample, so no concatenated joins count.
    return [compare(decode(sample, mapping), clear) for sample in windows]


def main():
    march_rows = labeled("march-clear.txt")
    tail = [(line, row) for line, row in march_rows if line >= "103L.08"]
    tail[0] = (tail[0][0], tail[0][1].split("cet ocasion", 1)[1])
    tail[0] = (tail[0][0], "cet ocasion" + tail[0][1])
    march = plain(tail)
    may = plain(labeled("may-clear.txt"))
    groups = cipher()
    old = key("key-c01.json")
    updated = key("key-c02.json")
    tagged = letters(" ".join(line for _, line in labeled("nov27-reading.txt")))
    print(f"March clear suffix: {len(march)} normalized letters. May draft: {len(may)}.")
    print(f"Cipher: {len(groups)} groups, {len(labeled('cipher-104.txt'))} main lines.")
    for label, sequence in [("c01", decode(groups, old)), ("c02", decode(groups, updated)),
                            ("27 Nov tagged reading", tagged)]:
        for clear_name, clear in [("March", march), ("May", may)]:
            matches = compare(sequence, clear)
            print(f"{label} vs {clear_name}: {matches}/{len(clear)}, {matches/len(clear):.3f}")
    # A control swaps values while preserving nulls, unknowns and the group distributions.
    generator = random.Random(17640306)
    active = [g for g in updated if updated[g]]
    bag = [updated[g] for g in active]
    controls = []
    for _ in range(200):
        generator.shuffle(bag)
        controls.append(compare(decode(groups, updated | dict(zip(active, bag))), march))
    print(f"March, c02, maximum of 200 shuffled keys: {max(controls)}/{len(march)}")

    windows = [part.split() for tag, part in re.findall(r"\[(\d+[LR])\]([^\[]*)",
                                                        read("swedish-windows.txt"))]
    finland = letters(read("finland-clear.txt").split("\n", 1)[1])
    values = swedish_run(windows, finland, old)
    print(f"Swedish windows in order, c01, matching letters in 5+ blocks: {values}; sum {sum(values)}")
    active = [g for g in old if old[g]]
    bag = [old[g] for g in active]
    controls = []
    for _ in range(200):
        generator.shuffle(bag)
        controls.append(sum(swedish_run(windows, finland, old | dict(zip(active, bag)))))
    print(f"Swedish windows, c01, maximum sum with 200 shuffled keys: {max(controls)}")
    dateline = "108 490 281 552 578 218 448 724 346 455 130 344 345".split()
    print("89R dateline, c02 unmodified:", decode(dateline, updated))
    anchor = "660 554 608 610 660 123".split()
    print("88L.04, c01 unmodified:", decode(anchor, old))
    print("88L.04, c02 unmodified:", decode(anchor, updated))


if __name__ == "__main__":
    main()
