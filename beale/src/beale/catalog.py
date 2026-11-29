"""Select pre-1885 English texts from the Project Gutenberg catalog."""
from __future__ import annotations

import csv
import re
from dataclasses import dataclass

from .paths import CORPUS

YEARS = re.compile(
    r"(?P<b>\d{1,4})?\??\s*(?P<bbce>BCE)?\s*-\s*(?P<d>\d{1,4})\??\s*(?P<dbce>BCE)?(?:\s|$|\[|;)")
CUTOFF = 1885


@dataclass
class Entry:
    id: int
    title: str
    authors: str
    subjects: str
    shelves: str
    rule: str


def death_years(authors: str) -> list[int | None]:
    """Death year for every person listed (None when unknown or still living)."""
    out = []
    for person in filter(None, (p.strip() for p in authors.split(";"))):
        m = YEARS.search(person + " ")
        if not m or not m.group("d"):
            out.append(None)
            continue
        d = int(m.group("d"))
        out.append(-d if m.group("dbce") else d)
    return out


def select(whitelist: dict[int, str] | None = None) -> list[Entry]:
    """Rule 'dated': every listed person (author, translator, editor...) died by 1885.
    Rule 'whitelist': hand-picked anonymous or traditional texts (e.g. the KJV Bible)."""
    whitelist = whitelist or {}
    rows = []
    with open(CORPUS / "pg_catalog.csv", encoding="utf8", newline="") as f:
        for r in csv.DictReader(f):
            if r["Type"] != "Text" or r["Language"] != "en":
                continue
            i = int(r["Text#"])
            ds = death_years(r["Authors"])
            if i in whitelist:
                rule = "whitelist"
            elif ds and all(d is not None and d <= CUTOFF for d in ds):
                rule = "dated"
            else:
                continue
            rows.append(Entry(i, r["Title"].replace("\n", " "), r["Authors"], r["Subjects"], r["Bookshelves"], rule))
    return rows
