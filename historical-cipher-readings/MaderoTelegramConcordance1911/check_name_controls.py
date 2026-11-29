"""How sensitive is the Gabriel hypothesis to which names trained the table?"""

from itertools import product

from check_gabriel import fit, predict, read_pairs


def training_pairs(spans, words):
    return [pair for span, word in zip(spans, words, strict=True)
            for pair in zip(span, word, strict=True)]


def main():
    spans = read_pairs()[:3]
    for given_name in ("MANEL", "MANUL"):
        words = [given_name + "CARDENAS", "DANIEL", "CARRANZA"]
        for missing in range(len(words)):
            keep = [i for i in range(len(words)) if i != missing]
            samples = training_pairs([spans[i] for i in keep], [words[i] for i in keep])
            model = fit(samples)
            assert model is not None
            reading = predict(spans[missing], model)
            assert all(got == "?" or got == want for got, want in zip(reading, words[missing], strict=True))
            print("Withheld", words[missing], "->", reading)

    # Keep each name's letter counts and cyclic order but vary its starting
    # point. Test every single deletion, including those that fail unrotated.
    full = "MANUELCARDENAS"
    surviving = []
    tried = 0
    for i, omitted in enumerate(full):
        words = (full[:i] + full[i + 1:], "DANIEL", "CARRANZA")
        for shifts in product(*(range(len(word)) for word in words)):
            rotated = [word[j:] + word[:j] for word, j in zip(words, shifts, strict=True)]
            model = fit(training_pairs(spans, rotated))
            tried += 1
            if model is not None:
                row_count = len(set(model[0].values()))
                surviving.append((i + 1, omitted, shifts, row_count))
    assert tried == 8736
    assert surviving == [(i, omitted, (0, 0, 0), rows)
                         for i, omitted, rows in ((4, "U", 3), (5, "E", 3), (6, "L", 4), (7, "C", 5))]
    print("Consistent cyclic placements:", len(surviving), "of", tried)
    for result in surviving:
        print(result)


if __name__ == "__main__":
    main()
