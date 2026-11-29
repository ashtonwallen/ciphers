"""Check a historically motivated crib against the four April 27 cipher spans."""

import csv
from pathlib import Path


def read_pairs():
    with Path(__file__).with_name("gabriel.tsv").open(encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    spans = []
    for row in rows:
        letters = "".join(row["ciphertext"].upper().split())
        if len(letters) % 2:
            raise ValueError(letters)
        spans.append([letters[n:n + 2] for n in range(0, len(letters), 2)])
    return spans


def infer_rows(samples):
    """If two pairs share a column and plaintext, pool their row labels."""
    labels = {pair[0]: frozenset(pair[0]) for pair, _ in samples}
    seen = {}
    for (first, second), letter in samples:
        other = seen.setdefault((second, letter), first)
        merged = labels[first] | labels[other]
        for member in merged:
            labels[member] = merged
    return labels


def fit(samples):
    labels = infer_rows(samples)
    cells = {}
    for (first, second), letter in samples:
        position = (labels[first], second)
        if cells.setdefault(position, letter) != letter:
            return None
    return labels, cells


def predict(pairs, model):
    labels, cells = model
    return "".join(cells.get((labels.get(first), second), "?") for first, second in pairs)


def main():
    first, second, third, last = read_pairs()
    full_name = "MANUELCARDENAS"
    cases = []
    for position, omitted in enumerate(full_name):
        shorter = full_name[:position] + full_name[position + 1:]
        samples = [*zip(first, shorter, strict=True),
                   *zip(second, "DANIEL", strict=True),
                   *zip(third, "CARRANZA", strict=True)]
        model = fit(samples)
        if model is None:
            continue
        labels, cells = model
        grouped = sorted("".join(sorted(group)) for group in set(labels.values()))
        literal_map = dict(samples)
        direct = "".join(literal_map.get(pair, "?") for pair in last)
        result = predict(last, model)
        cases.append((omitted, result))
        print(f"{shorter:14}  {','.join(grouped):20}  {len(cells):2} cells  "
              f"direct {direct}  pooled {result}")
    assert cases == [(c, "ESA?ES?E?A") for c in "UELC"]


if __name__ == "__main__":
    main()
