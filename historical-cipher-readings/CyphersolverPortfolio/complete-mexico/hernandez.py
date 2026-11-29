"""Reproduce the Hernández card readings with Python 3. No downloads required."""

PAIRS = ("LA", "NE", "RI", "SO", "TU")
SWAP = str.maketrans(
    {letter: pair[1 - index] for pair in PAIRS for index, letter in enumerate(pair)}
)

MESSAGES = {
    "CMXV.17.1672.2-2, April 1": (
        ("CHRHT LHTL", "CHIHU AHUA"),
        ("SJRELGL", "OJINAGA"),
    ),
    "CMXV.15.1437.1, March 30": (
        ("VRAALINLA", "VILLAREAL"),
        ("OLADIL", "SALDRA"),
        ("DSCRNEUSO", "DOCIENTOS"),
        ("HSMBINO", "HOMBRES"),
        ("CLESE", "CANON"),
        ("MLENJLDS", "MANEJADO"),
        ("PSI", "POR"),
    ),
    "CMXV.15.1432.4-4, March 29": (
        ("USULA", "TOTAL"),
        ("HSMBIO", "HOMBRS"),
    ),
}


def main():
    for title, runs in MESSAGES.items():
        print(title)
        for cipher, expected in runs:
            result = cipher.translate(SWAP)
            if result != expected or result.translate(SWAP) != cipher:
                raise ValueError(f"{cipher} -> {result}, expected {expected}")
            print(f"  {cipher} -> {result}")
        print(f"  {len(runs)} words, {sum(len(c.replace(' ', '')) for c, _ in runs)} letters")
    # In the March 28 incoming telegram the word crosses two five-letter groups.
    incoming = "EULHS MBINO".replace(" ", "").translate(SWAP)
    if incoming != "NTAHOMBRES":
        raise ValueError(f"March 28 comparison failed: {incoming}")
    print(f"March 28 comparison: EULHS MBINO -> {incoming} (end of SESENTA, then HOMBRES)")


if __name__ == "__main__":
    main()
