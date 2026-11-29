"""Replay the F.F.C.C. ciphertext from Le Figaro, September 3, 1898."""

ALPHABET = "abcdefghijklmnopqrstuvxyz"
CIPHERTEXT = "Xfxjhtaxz. hqjxrtsz js fxltssj."
PLAINTEXT = "Rarecourt. clermont en argonne."


def shift(text, distance):
    rotated = ALPHABET[distance:] + ALPHABET[:distance]
    table = str.maketrans(ALPHABET + ALPHABET.upper(), rotated + rotated.upper())
    return text.translate(table)


if __name__ == "__main__":
    assert len(ALPHABET) == 25
    assert all(c.lower() in ALPHABET for c in CIPHERTEXT if c.isalpha())
    assert sum(c.isalpha() for c in CIPHERTEXT) == 26
    assert shift(CIPHERTEXT, -5) == PLAINTEXT
    assert shift(PLAINTEXT, 5) == CIPHERTEXT
    print(PLAINTEXT, "26/26 cipher letters, in both directions.")
