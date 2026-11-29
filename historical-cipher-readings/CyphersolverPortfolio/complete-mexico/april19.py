"""Apply the unchanged Clave G.A. to each coded span on the 4:08 p.m. form."""

COLUMNS = "BLRAFQENHDXYOSJ"
ROWS = (("WZCTG", "RIYMSOÑUAQBLTEK"), ("MVPKI", "EFVNPWADGXHCJZO"))
KEY = {
    row + column: value
    for labels, values in ROWS
    for row in labels
    for column, value in zip(COLUMNS, values)
}
RUNS = (
    ("IEGBT AZLWF COGLP YTLWO", "ARMISTICIT"),
    ("CHTHY", "AA[Y]"),
    ("ZTWBG LZNKA MLMK PBZF GOTH", "?RIUNF?ESTA"),
    ("COAHY", "T?[Y]"),
    ("GTHBI BKHZN", "??EGU"),
    ("PYZQN ZAIBX", "CO???"),
    ("PNIBK FIEMS", "DEPAZ"),
    ("FMCIL", "??[L]"),
    ("GOWBT HZOCQ", "TRATO"),
)


def read(text, offset=0):
    text = text.replace(" ", "")[offset:]
    pairs_end = len(text) - len(text) % 2
    result = "".join(KEY.get(text[i:i + 2], "?") for i in range(0, pairs_end, 2))
    if pairs_end < len(text):
        result += f"[{text[-1]}]"
    return result


if __name__ == "__main__":
    for cipher, expected in RUNS:
        decoded = read(cipher)
        if decoded != expected:
            raise ValueError(f"{cipher}: {decoded} differs from {expected}")
        print(f"{cipher:28} {decoded:16} one-character offset: {read(cipher, 1)}")
