"""Validate and align the five separately transcribed witnesses to dispatch No. 19."""

import argparse
import csv
import re
from pathlib import Path


# The numbering follows the corrected duplicate. Choosing the first 379 141
# as the retained pair in the register fixes the display, not the copyist's action.
WITNESSES = {
    "signed": (7, 98, {27}),
    "duplicate": (10, 99, set()),
    "triplicate": (11, 98, {44}),
    "fourth": (11, 98, {44}),
    "register": (10, 86, {44, *range(60, 72)}),
}
TOKEN = re.compile(r"\+?(?P<base>[0-9]{1,3})[\^_]*\??")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def base_of(token):
    return TOKEN.fullmatch(token).group("base") if token else None


def read_witnesses(path):
    lines = {name: [] for name in WITNESSES}
    with path.open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source, delimiter="\t"):
            name = row["witness"]
            number = int(row["manuscript_line"])
            require(name in lines, f"Unknown witness {name}")
            require(number == len(lines[name]) + 1, f"{name}: unexpected line {number}")
            tokens = row["groups"].split()
            require(tokens and all(TOKEN.fullmatch(t) for t in tokens),
                    f"{name} line {number}: malformed group")
            require(all("?" not in t for t in tokens) or row["notes"],
                    f"{name} line {number}: uncertainty needs a note")
            lines[name].append(tokens)
    return lines


def align(lines):
    table = {}
    for name, (expected_lines, expected_count, gaps) in WITNESSES.items():
        tokens = [token for line in lines[name] for token in line]
        require(len(lines[name]) == expected_lines, f"{name}: manuscript line count")
        require(len(tokens) == expected_count, f"{name}: group count")
        require(len(tokens) + len(gaps) == 99, f"{name}: alignment length")
        source = iter(tokens)
        table[name] = [None if n in gaps else next(source) for n in range(1, 100)]
    return table


def verify(table):
    reference = table["duplicate"]
    for name, tokens in table.items():
        for position, (token, reference_token) in enumerate(zip(tokens, reference), 1):
            if token is None:
                continue
            expected = base_of(reference_token)
            if name == "signed":
                expected = {42: "370", 69: "460"}.get(position, expected)
            require(base_of(token) == expected, f"{name} group {position}: {token}")

        require(tokens[82] == "280_", f"{name}: later 280 lacks underdot")
        if name != "signed":
            require(tokens[26] == "280", f"{name}: earlier 280 should be unmarked")
        require([t for t in tokens if t and t.startswith("+")] ==
                (["+352"] if name == "duplicate" else []), f"{name}: caret")
        require([base_of(t) for t in tokens[-3:]] == ["619", "525", "27"],
                f"{name}: final three groups")

    require([base_of(t) for t in reference[40:45]] ==
            ["417", "379", "365", "352", "102"], "duplicate: sit down passage")
    require((reference[65], reference[68]) == ("460", "466"), "duplicate: money groups")
    for name, tokens in table.items():
        passage = [base_of(t) for t in tokens[56:72] if t]
        if name == "register":
            require(passage == ["206", "379", "141", "180"], "short register reading")
        else:
            require(len(passage) == 16 and passage[1:3] == passage[-3:-1] == ["379", "141"],
                    f"{name}: repeated to be in the longer reading")


def verify_signed_glosses(path, signed_lines):
    text = path.read_text(encoding="utf-8")
    rows = re.findall(r"^\| S(\d+) \| `([^`]+)` \|$", text, re.MULTILINE)
    require(len(rows) == len(signed_lines), "red glosses: row count")
    for line_number, ((label, content), signed) in enumerate(zip(rows, signed_lines), 1):
        pairs = [pair.partition("/") for pair in content.split()]
        require(int(label) == line_number, "red glosses: line order")
        require([number for number, _, gloss in pairs] == signed,
                f"red glosses, line {label}: number or mark differs from groups.tsv")
        require(all(slash and re.fullmatch(r"[A-Za-z]+[?,]?", gloss)
                    for number, slash, gloss in pairs), f"red glosses, line {label}: empty or invalid gloss")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--alignment", action="store_true",
                        help="print all 99 positions with their marks and uncertainties")
    options = parser.parse_args()
    lines = read_witnesses(Path(__file__).with_name("groups.tsv"))
    table = align(lines)
    verify(table)
    verify_signed_glosses(Path(__file__).with_name("reading.md"), lines["signed"])
    print("Witness\tManuscript lines\tNumber groups\t206-to-180 passage")
    for name, groups in table.items():
        count = sum(t is not None for t in groups)
        passage_count = sum(t is not None for t in groups[56:72])
        print(f"{name}\t{len(lines[name])}\t{count}\t{passage_count}")
    print("Total: 479 written groups. The duplicate's inserted 352 counts once.")
    print("All 98 red glosses align with the seven numerical lines of the signed copy.")
    if options.alignment:
        print("\nDuplicate position\t" + "\t".join(table))
        for i, row in enumerate(zip(*table.values()), 1):
            print(f"{i}\t" + "\t".join(token or "-" for token in row))


if __name__ == "__main__":
    main()
