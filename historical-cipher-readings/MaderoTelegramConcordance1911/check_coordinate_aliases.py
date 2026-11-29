"""Test the proposed ending when every plaintext letter has exactly one cell."""

from collections import defaultdict
from itertools import combinations

from check_gabriel import read_pairs


def coordinate_classes(samples, axis):
    """A letter occurring in multiple pairs forces both coordinates to agree."""
    labels_by_letter = defaultdict(set)
    for pair, letter in samples:
        labels_by_letter[letter].add(pair[axis])
    classes = {pair[axis]: {pair[axis]} for pair, _ in samples}
    for labels in labels_by_letter.values():
        merged = set.union(*(classes[symbol] for symbol in labels))
        for symbol in merged:
            classes[symbol] = merged
    return {symbol: "".join(sorted(group)) for symbol, group in classes.items()}


def place(samples):
    rows = coordinate_classes(samples, 0)
    columns = coordinate_classes(samples, 1)
    cells = defaultdict(set)
    for (row, column), letter in samples:
        cells[rows[row], columns[column]].add(letter)
    conflicts = {cell: values for cell, values in cells.items() if len(values) > 1}
    # A conflict in the forced classes survives every further coordinate merger.
    return rows, columns, cells, conflicts


def main():
    spans = read_pairs()
    ending = list(zip(spans[3], "ESAOESPERA", strict=True))
    full = "MANUELCARDENAS"
    names_only, with_ending = [], []
    print("omission   conflict cells in names   conflict cells with ending")
    for i, omitted in enumerate(full):
        short = full[:i] + full[i + 1:]
        words = (short, "DANIEL", "CARRANZA")
        names = [pair for span, word in zip(spans[:3], words, strict=True)
                 for pair in zip(span, word, strict=True)]
        _, _, _, prior_errors = place(names)
        complete = names + ending
        rows, columns, cells, errors = place(complete)
        print(f"{i + 1:2} {omitted}              {len(prior_errors):2}                        {len(errors):2}")
        if not prior_errors:
            names_only.append(short)
        if short == "MANELCARDENAS":
            assert errors == {("ENQ", "FPR"): {"O", "R"}}
        if not errors:
            with_ending.append(short)
            fitted = rows, columns, cells, {pair for pair, _ in complete}

    assert names_only == ["MANELCARDENAS", "MANULCARDENAS"]
    assert with_ending == ["MANULCARDENAS"]
    rows, columns, cells, seen = fitted
    row_classes = sorted(set(rows.values()))
    column_classes = sorted(set(columns.values()))
    assert row_classes == ["ASV", "BHY", "ENQ"]
    assert column_classes == ["B", "D", "F", "G", "L", "PR", "T"]
    assert len(cells) == 14
    print("Unique-letter fits, names alone:", ", ".join(names_only))
    print("With ESA O ESPERA:", ", ".join(with_ending))
    print("rows / columns", *column_classes)
    for row in row_classes:
        print(row, *(next(iter(cells.get((row, col), {"."}))) for col in column_classes))

    # Additional column mergers are possible only when the two occupied
    # subsets of rows are disjoint. Distinct cells already have distinct letters.
    allowed = [(a, b) for a, b in combinations(column_classes, 2)
               if all((row, a) not in cells or (row, b) not in cells for row in row_classes)]
    assert allowed == [("B", "D"), ("B", "L"), ("B", "T")]
    print("Possible optional column aliases, mutually exclusive:", allowed)
    for pair, expected in {"EF": "O", "QF": "O", "AP": "P", "VP": "P",
                           "HP": "E", "YP": "E", "NR": "R", "QR": "R"}.items():
        assert pair not in seen and cells[rows[pair[0]], columns[pair[1]]] == {expected}
        print(f"Untested pair {pair} would give {expected}")


if __name__ == "__main__":
    main()
