"""Replay the two digit strings transcribed from CEHM CMXV.33.3231."""

JUNE_PENCIL = {
    15: "G", 16: "A", 24: "M", 51: "L", 55: "O", 62: "E",
    66: "A", 67: "I", 82: "N", 85: "O", 96: "A",
}
JUNE_ROWS = {11: "C", 17: "I", 22: "N", 25: "O", 65: "G"}
MAY_NAME = {13: "B", 63: "B", 29: "LL"}
MESSAGES = (
    ("3231.1-2", ((66, 51), (67, 22, 65), (13, 55, 82, 67, 29, 16), (62, 82)),
     "AL ING BONILLA EN", 11),
    ("3231.2-2", ((66, 51), (67, 22, 15), (63, 85, 22, 17, 29, 96), (11, 25, 24, 85)),
     "AL ING BONILLA COMO", 13),
)


def read(words, key):
    return " ".join("".join(key.get(group, f"[{group}]") for group in word)
                    for word in words)


def main():
    june = JUNE_PENCIL | JUNE_ROWS
    for label, words, expected, june_count in MESSAGES:
        groups = [group for word in words for group in word]
        assert sum(group in june for group in groups) == june_count
        completed = read(words, june | MAY_NAME)
        assert completed == expected
        print(f"{label}  {june_count}/{len(groups)} before fitting the name  {read(words, june)}")
        print(f"            {len(groups)}/{len(groups)} with the three May values  {completed}")


if __name__ == "__main__":
    main()
