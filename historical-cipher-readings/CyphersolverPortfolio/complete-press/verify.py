"""Reproduce the five Le Figaro readings and test the proposed C.H. repair.

python verify.py needs only Python 3. Press scans and catalogue status are
linked in READINGS.md. The inputs below are transcribed from the clippings.
"""
from string import ascii_lowercase

FRENCH = "abcdefghijklmnopqrstuvxyz"
REFLECTION = "abcdefghijklmnopqrstuvxz"
LATIN = ascii_lowercase


def transpose(text, source, target):
    alphabet = str.maketrans(source + source.upper(), target + target.upper())
    if any(c.isascii() and c.isalpha() and c.lower() not in source for c in text):
        raise ValueError("A printed letter is absent from the specified alphabet")
    return text.translate(alphabet)


# For the shifts the integer is the distance to move for DECODING.
# For G.O. the explicit reversed alphabet supplies a reciprocal completion.
READINGS = [
    ("78", FRENCH, 2,
     """Hc r’ybmpc. Rc tmgp cqr kml qcsj zmlfcsp.""",
     """Je t’adore. Te voir est mon seul bonheur."""),
    ("H", FRENCH, -1,
     """Sjfo rvf upj pdvqf qfotf eftjs ibuf uf xpjs.""",
     """Rien que toi ocupe pense desir hate te voir."""),
    ("GO", REFLECTION, None,
     """Zplt ljp ot fjdssgt lzpf z ejp ijdg ozlzpf.""",
     """Aime moi je souffre mais a toi pour jamais."""),
    ("K.P.", FRENCH, -7,
     """Dvpsh svunbltx ql uhp zljc kl tvb tl xzvcdhub
ycl bc t hptl lb xlual bvcqvcz h tvp xvczbhub
ql bhptl hdlj bhub klmvzjla lb kl blukzlaa
bc la tvu avcjp th qvpl ql dhpa lumpu’ bl
xzlualz iplu mvzb acz tvu jvlcz ycp bpkvsh.""",
     """Voila longtemp je nai recu de mot me prouvant
que tu m aime et pense toujour a moi pourtant
je taime avec tant deforces et de tendress
tu es mon souci ma joie je vais enfin’ te
prenser bien fort sur mon coeur qui tidola."""),
    ("unsigned", LATIN, -1,
     """Usft sfdpoobjttbou ef upvu — wpvt buufoet upv-
kpvst — pv fu dpnnfou fowpzfs cpvrvjo eftjsf
— sfqpoefa qbs boobmft bjnfft — Sztdl.""",
     """Tres reconnaissant de tout — vous attends tou-
jours — ou et comment envoyer bouquin desire
— repondez par annales aimees — Rysck."""),
]


def vigenere(text, key, direction):
    return "".join(
        FRENCH[(FRENCH.index(c) + direction * FRENCH.index(key[i % len(key)])) % len(FRENCH)]
        for i, c in enumerate(text.lower())
    )


def main():
    count = 0
    for name, alphabet, shift, ciphertext, expected in READINGS:
        target = alphabet[::-1] if shift is None else alphabet[shift:] + alphabet[:shift]
        reading = transpose(ciphertext, alphabet, target)
        if reading != expected or transpose(reading, target, alphabet) != ciphertext:
            raise ValueError(f"Transcription or key mismatch for {name}")
        letters = sum(c.lower() in alphabet for c in ciphertext)
        count += letters
        print(f"{name}: {letters} letters; exact round trip.")
        print(reading)

    # This second G.O. fragment comes from a different issue. The alphabet
    # used for the first message gives these first three words verbatim,
    # plus the second-person pronoun. The final word is uncertain.
    holdout = "ot E zplt cjdugzpf et"
    assert transpose(holdout, REFLECTION, REFLECTION[::-1]) == "je T aime voudrais te"

    key = "cead"
    first, last = "lipdtx", "yaoltghbqol"
    assert vigenere(first, key, -1) == "jepars"
    assert vigenere(last, key, -1) == "vvoirchyokl"
    repaired = vigenere("vvoirchezmoi", key, 1)
    assert repaired == "yaoltghhbqol" and repaired.replace("hh", "h", 1) == last
    print(f"{count} letters across five catalogue entries. C.H. requires one added h.")


if __name__ == "__main__":
    main()

