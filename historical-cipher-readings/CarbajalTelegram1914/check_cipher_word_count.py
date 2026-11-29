"""Audit each body word of CMXV.35.3464.1 and reproduce its graded count."""

import csv
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parent
LEDGER = ROOT / "data" / "cipher-word-audit.tsv"
TIER_TOTALS = {  # occurrences, distinct groups
    "quotation": (17, 13),
    "quotation_order": (2, 2),
    "page": (13, 12),
    "page_order": (2, 2),
    "routing": (3, 3),
    "lemma": (1, 1),
    "open": (2, 2),
}

# Independently classified clear spellings from the fourteen lines of the
# form. An added, missing or misidentified codeword must not pass as clear.
CLEAR_WORDS = set("""
estos momentos una de la mañana recibo el siguiente mensaje urgente
favor transmitir en clave directamente señor presidente y con caracter
muy lo que sigue por mi conducto expresa usted en la ofrece paraque
desde luego a entregando al dandole este fin del con la delos de
desinteresadamente prometiendo si tiene para sea aceptado sera nombrado se
""".split())


def body_tokens(text):
    lines = text.splitlines()
    start = next(i for i, line in enumerate(lines) if line.lstrip().startswith("Estos momentos"))
    body = lines[start:]
    if len(body) != 14:
        raise ValueError(f"Expected 14 body lines, found {len(body)}")
    return [(word.casefold().strip(".,:;!?"), n)
            for n, line in enumerate(body, start=1) for word in line.split()]


def check():
    with LEDGER.open(encoding="utf-8") as src:
        rows = list(csv.DictReader(src, delimiter="\t"))
    by_head = {r["group"].split()[0]: r for r in rows}
    assert len(by_head) == len(rows) == 35
    assert set(by_head).isdisjoint(CLEAR_WORDS)
    assert {r["tier"] for r in rows} == set(TIER_TOTALS)

    tokens = body_tokens((ROOT / "transcription.txt").read_text(encoding="utf-8"))
    occurrences = defaultdict(list)
    seen_clear = set()
    line_counts = Counter()
    crossings = []
    cancellations = []
    markers = []
    i = 0
    while i < len(tokens):
        word, line = tokens[i]
        i += 1
        if word == "[tachado]":
            cancellations.append(line)
            continue
        if word in CLEAR_WORDS:
            seen_clear.add(word)
            continue
        if word not in by_head:
            raise ValueError(f"Unclassified word {word!r} at body line {line}")
        group = by_head[word]["group"]
        if group.endswith(" cerodos"):
            if i == len(tokens) or tokens[i][0] != "cerodos":
                raise ValueError(f"Missing CERODOS after {word!r} on body line {line}")
            marker_line = tokens[i][1]
            markers.append(marker_line)
            if marker_line != line:
                crossings.append((line, marker_line, group))
            i += 1
        occurrences[group].append(line)
        line_counts[line] += 1

    assert seen_clear == CLEAR_WORDS
    assert cancellations == [6]
    assert markers == [2, 6, 7, 9, 9, 12]
    assert crossings == [(1, 2, "custodia cerodos"), (11, 12, "turin cerodos")]
    for row in rows:
        expected_lines = [int(n) for n in row["start_lines"].split(",")]
        assert occurrences[row["group"]] == expected_lines, row["group"]
    assert [line_counts[n] for n in range(1, 15)] == [
        1, 2, 0, 0, 5, 3, 3, 2, 4, 5, 2, 1, 7, 5
    ]
    print("Tier                 Occurrences  Distinct")
    for tier, expected in TIER_TOTALS.items():
        groups = [r["group"] for r in rows if r["tier"] == tier]
        count = sum(len(occurrences[g]) for g in groups)
        assert (count, len(groups)) == expected
        print(f"{tier:20} {count:11} {len(groups):9}")
    total = sum(line_counts.values())
    assert total == 40
    print(f"All coded groups     {total:11} {len(rows):9}")
    print(f"{len(markers)} occurrences of CERODOS; {total + len(markers)} typed cipher tokens")
    print("Group starts, lines 1–14:", [line_counts[n] for n in range(1, 15)])


if __name__ == "__main__":
    check()
