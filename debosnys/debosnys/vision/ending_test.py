from collections import Counter
from fractions import Fraction
from math import prod

from verse_transcription import lines


def pairings(count):
    return prod(range(1, count, 2))


def evaluate(final_glyphs):
    pairs = list(zip(final_glyphs[::2], final_glyphs[1::2]))
    observed = sum(first == second for first, second in pairs)
    frequencies = Counter(final_glyphs)
    maximum = sum(count // 2 for count in frequencies.values())
    if observed != maximum:
        raise ValueError("This exact calculation expects all possible identical pairs")
    numerator = (
        prod(pairings(count + (count % 2)) for count in frequencies.values())
        * pairings(sum(count % 2 for count in frequencies.values()))
    )
    probability = Fraction(numerator, pairings(len(final_glyphs)))
    return observed, probability


reference = [line[-1] for line in lines()]
variants = {
    "published forms": reference,
    "preserve interior dot and arrow orientation": list(reference),
}
variants["preserve interior dot and arrow orientation"][9] = "VENUS_TARGET"
variants["preserve interior dot and arrow orientation"][15] = "MARS_II_RIGHT"

for name, forms in variants.items():
    matches, p = evaluate(forms)
    print(f"{name}: {matches}/10 matches, exact exchangeable-ending p = {p} ({float(p):.3g})")
