"""Read the five Figaro notices using only the first printed numeral as a key."""

import re


# The first number sets A's value. Colons, spaces, stops and commas below
# record the typesetter's divisions. Brackets are unnecessary in literal output.
NOTICES = (
    ("1898-07-02", "2. 20 16 7 : 2 21 : 20 22 17 : 6 4 19 : 21 14 : 7 16 13",
     "SOF AT SUP ECR TM FOL"),
    ("1898-09-17", "5. 24 : 19 25 6 : 17 9. 24 25 9. 13 17 20 : 26 : 13 18 23 13.",
     "T OUB ME TUE IMP V INSI"),
    ("1898-10-16", "2. 5 10 : 14 : 4 6. 18 : 21 22. 2 : 17 : 14 6. 7 2 10 : 21 : 20 16 22 7 :",
     "DI M CE Q TU A P ME FAI T SOUF"),
    ("1898-10-22", "2. 6 4 16 22 21 6, 20 22 17 19 : 17 19 10 6 19 6. 6 4 19 10.",
     "ECOUTE SUPR PRIERE ECRI"),
    ("1899-02-23", "3. 18 14 7 23 20 7. 3 24 : 22 : 22 3. 5 10 7 20 11 22 : 21 17 23",
     "PLEURE AV T TA CHERIT SOU"),
)


def check(date, printed, expected):
    head, body = printed.split(".", 1)
    first = int(head)
    words = [list(map(int, re.findall(r"\d+", group)))
             for group in re.split(r"[.:,]", body) if group.strip()]
    assert all(0 <= number - first < 26 for group in words for number in group)
    decoded = " ".join("".join(chr(ord("A") + n - first) for n in word) for word in words)
    assert decoded == expected, (date, decoded)
    assert [[ord(c) - ord("A") + first for c in w] for w in expected.split()] == words
    n = sum(map(len, words))
    print(f"{date}  A={first}  {n:2d} letters  {decoded}")
    return n


if __name__ == "__main__":
    print("Verified letters:", sum(check(*notice) for notice in NOTICES))
