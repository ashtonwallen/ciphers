"""Check that the 31-line guide accounts for the entire normalized March suffix."""

import csv
from pathlib import Path

from check import labeled, letters, plain


def main():
    path = Path(__file__).with_name("march-lines.tsv")
    with path.open(encoding="utf-8", newline="") as source:
        mapping = list(csv.DictReader(source, delimiter="\t"))
    assert [row["cipher_line"] for row in mapping] == [line for line, _ in labeled("cipher-104.txt")]
    sequence = letters("".join(row["corresponding_contemporary_text"] for row in mapping))
    suffix = plain([(line, text) for line, text in labeled("march-clear.txt") if line >= "103L.08"])
    suffix = suffix[suffix.index("cetocasion"):]
    assert len(suffix) == 1331, len(suffix)
    for pos, (guide, witness) in enumerate(zip(sequence, suffix)):
        if guide != witness:
            raise ValueError(f"Mismatch at {pos}: {sequence[pos:pos+30]} / {suffix[pos:pos+30]}")
    assert sequence == suffix
    print(f"{len(mapping)} manuscript lines account for all {len(sequence)} normalized letters of the clear suffix.")
    print("The comparison checks order and completeness. Some cipher line boundaries are approximate.")


if __name__ == "__main__":
    main()
