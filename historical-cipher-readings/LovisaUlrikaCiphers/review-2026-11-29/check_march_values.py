"""Check local group assignments against transcribed archival text using frozen c02."""

import re

from check import key, labeled, letters, plain, read


def groups(text):
    return re.findall(r"\d+\??", re.sub(r"\[del:[^\]]*\]", "", text))


def has_window(sequence, window):
    return any(sequence[i:i + len(window)] == window for i in range(len(sequence)))


def main():
    mapping = key("key-c02.json")
    absent = "161 270 366 429 550 529 589".split()
    assert all(n not in mapping for n in absent)
    cipher = dict(labeled("cipher-104.txt"))
    clear = dict(labeled("march-clear.txt"))
    other = dict(line.split(maxsplit=1) for line in read("independent-windows.txt").splitlines()
                 if line and not line.startswith("#"))
    nov = dict(labeled("nov27-reading.txt"))
    assert "‹1› {membres}" in nov["105L04"]

    def check_window(label, cipher_rows, window, clear_rows, fragment, assignments):
        sequence = groups(" ".join(cipher_rows))
        assert has_window(sequence, window.split()), label
        crib = letters(fragment)
        assert crib in plain([("", row) for row in clear_rows]), label
        decoded = "".join(assignments.get(g.rstrip("?"), mapping.get(g.rstrip("?"), "#"))
                          for g in window.split())
        assert decoded == crib, (label, decoded, crib)
        print(f"{label}: {window} -> {fragment}")

    # The preceding PE U PE U is present on the baseline. Its A was added above the line.
    assert has_window(groups(cipher["105L04"]), "505 636 505 636 550 418 255 161 578".split())
    assert letters("peu a peu quelques membres") in letters(clear["103R.05"])
    # With M, EM and S fixed, every nonempty split of the two remaining groups is tried.
    word = letters("quelques membres")
    solutions = [(word[:i], word[j:-1]) for i in range(1, len(word))
                 for j in range(i + 1, len(word) - 1)
                 if word[i:j] == mapping["418"] + mapping["255"] and word[-1] == mapping["578"]]
    assert solutions == [("quelques", "bre")], solutions
    print("March 105L.04: exact splits for (550, 161):", solutions)

    tests = [
        ("March 104R.10", ["104R10"], "399 429 598? 448 170 556 618", ["103L.16"], "la même sincérité", {"429": "meme"}),
        ("March 105L.03", ["105L03"], "219 581 473 429 540 400 190", ["103R.03", "103R.04"], "disant même que la cour", {"429": "meme"}),
        ("March 105L.12", ["105L12", "105L13"], "429 107? 397 8 121 344 619 242", ["103R.11"], "même à l'amitié", {"429": "meme"}),
        ("March 104R.01", ["104R01"], "397 8 366 494", ["103L.08", "103L.09"], "l'intention où", {"366": "intention"}),
        ("March 104R.13a", ["104R13"], "396 7 366 494", ["103L.18"], "l'intention où", {"366": "intention"}),
        ("March 104R.13b", ["104R13"], "7 270 512 555 253", ["103L.18"], "étoit plus réel", {"270": "etoit"}),
        ("March 104R.13c", ["104R13"], "494 270 397 7 362", ["103L.18", "103L.19"], "où étoit l'Impératrice", {"270": "etoit"}),
    ]
    for label, c, window, p, fragment, values in tests:
        check_window(label, [cipher[x] for x in c], window, [clear[x] for x in p], fragment, values)

    for label, c, window, p, fragment, values in [
        ("August 112L.11", ["112L11"], "278 660 257 429 613", ["116X07", "116X08"], "faut en même tem", {"429": "meme"}),
        ("August 112L.11–12", ["112L11", "112L12"], "366 263 218 583", ["116X08"], "intention est de se", {"366": "intention"}),
        ("May 106L.06", ["106L06"], "218 397 17 366", ["106R13"], "de l'intention", {"366": "intention"}),
    ]:
        check_window(label, [other[x] for x in c], window, [other[x] for x in p], fragment, values)

    # Direct counterexamples to exporting 550=QUELQUES across this cipher.
    for c, p in [("108R07", "109R04"), ("109L09", "109R16")]:
        assert "550" in groups(other[c]) and "quelqu" not in letters(other[p])
        print(f"June {c}: transcribed 550; corresponding wording: {other[p]}")


if __name__ == "__main__":
    main()
