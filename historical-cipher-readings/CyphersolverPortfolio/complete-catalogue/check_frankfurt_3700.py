"""Compare the two historical tables by alphabet position; no dependencies."""

HEBREW = "אבגדהוזחטיכלמנסעפצקרשת"
ITALIAN = "abcdefghilmnopqrstuxyz"

# Frankfurt UB, Ms. hebr. oct. 256, f. 54v, from top to bottom, reading RTL.
# Letterforms in final position are normalized to the alphabet's ordinary form.
HEBREW_LOWER_ROWS = """
למנסעפצקרשת
צקרשתלמנסעפ
תלמנסעפצקרש
פצקרשתלמנסע
שתלמנסעפצקר
עפצקרשתלמנס
רשתלמנסעפצק
סעפצקרשתלמנ
נסעפצקרשתלמ
קרשתלמנסעפצ
מנסעפצקרשתל
""".split()

# Bellaso, La cifra (1553), as reproduced by Paolo Bonavoglia in Figure 3
# in the accompanying note. Lower lines read left to right. The printed u
# is the same alphabet position conventionally transcribed v.
ITALIAN_LOWER_ROWS = """
nopqrstuxyz
tuxyznopqrs
znopqrstuxy
stuxyznopqr
yznopqrstux
rstuxyznopq
xyznopqrstu
qrstuxyznop
pqrstuxyzno
uxyznopqrst
opqrstuxyzn
""".split()


def positions(alphabet, word):
    return [alphabet.index(letter) + 1 for letter in word]


def main():
    assert len(HEBREW) == len(ITALIAN) == 22
    assert len(HEBREW_LOWER_ROWS) == len(ITALIAN_LOWER_ROWS) == 11
    checked = 0
    for hebrew, italian in zip(HEBREW_LOWER_ROWS, ITALIAN_LOWER_ROWS):
        assert len(hebrew) == len(italian) == 11
        assert set(hebrew) == set(HEBREW[11:])
        assert positions(HEBREW, hebrew) == positions(ITALIAN, italian)
        checked += len(hebrew)
    print("11/11 ordered rows; %d/%d reciprocal pair positions" % (checked, checked))
    print("Row starts:", ", ".join(str(HEBREW.index(row[0]) + 1) for row in HEBREW_LOWER_ROWS))


if __name__ == "__main__":
    main()
