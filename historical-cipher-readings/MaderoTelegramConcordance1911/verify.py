"""Apply CEHM card CMXV.16.1557.1/0012 to the original telegram transcriptions."""

import csv
from collections import Counter
from pathlib import Path
import unicodedata


COLUMNS = "BLRAFQENHDXYOSJ"
ROWS = (("WZCTG", "RIYMSOÑUAQBLTEK"), ("MVPKI", "EFVNPWADGXHCJZO"))
KEY = {
    row + column: letter
    for labels, letters in ROWS
    for row in labels
    for column, letter in zip(COLUMNS, letters, strict=True)
}


def normalized_pencil(text):
    """Drop word breaks and accents for these pencil transcriptions."""
    decomposed = unicodedata.normalize("NFD", text.upper())
    return "".join(c for c in decomposed if c.isalpha())


def main():
    totals = Counter()
    with Path(__file__).with_name("runs.tsv").open(encoding="utf-8", newline="") as stream:
        for entry in csv.DictReader(stream, delimiter="\t"):
            cipher = "".join(entry["ciphertext"].upper().split())
            if len(cipher) % 2:
                raise ValueError(f"Unpaired character in {entry}")
            pairs = [cipher[n:n + 2] for n in range(0, len(cipher), 2)]
            decoded = "".join(KEY.get(pair, "?") for pair in pairs)
            pencil = normalized_pencil(entry["pencil"])
            if decoded != entry["literal"] or len(decoded) != len(pencil):
                raise ValueError(f"{entry['shelfmark']} run {entry['run']}: {decoded} / {pencil}")
            correct = sum(a == b for a, b in zip(decoded, pencil, strict=True))
            if correct != len(pencil) - decoded.count("?"):
                raise ValueError(f"Disagreement beyond missing pairs: {decoded} / {pencil}")
            errors = [f"{i + 1} {pair}" for i, pair in enumerate(pairs) if pair not in KEY]
            totals.update(letters=len(pairs), matches=correct, runs=1, exact=decoded == pencil)
            print(entry["shelfmark"], entry["run"], f"{correct}/{len(pairs)}",
                  decoded, ", ".join(errors))
    print(f"{totals['matches']}/{totals['letters']} positions match the pencil; "
          f"{totals['exact']}/{totals['runs']} runs match throughout.")


if __name__ == "__main__":
    main()
