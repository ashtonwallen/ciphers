"""Shared helpers: paths, lattice loading, text -> word-initial sequences."""
import json
import re
import unicodedata
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
RESULTS = ROOT / "results"
TEXTS = DATA / "texts"
INITIALS = DATA / "initials"

ALPHA = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
WORD_RE = re.compile(r"[A-Za-z]+(?:['’\-][A-Za-z]+)*")


def enc(s):
    return np.frombuffer(s.upper().encode("ascii"), dtype=np.uint8) - 65


def load_sources():
    return json.loads((DATA / "sources.json").read_text(encoding="utf-8"))


def text_ids(categories=None, include_baseline=False):
    """Yield (category, id, label) for every text in the manifest."""
    src = load_sources()
    for cat, items in src.items():
        if cat.startswith("_") or cat == "verse_categories":
            continue
        if cat == "baseline" and not include_baseline:
            continue
        if categories and cat not in categories:
            continue
        for tid, label in items.items():
            yield cat, tid, label


def normalise(text):
    text = unicodedata.normalize("NFKD", text)
    return "".join(c for c in text if not unicodedata.combining(c))


def strip_gutenberg(text):
    start = re.search(r"\*\*\* ?START OF (THE|THIS) PROJECT GUTENBERG[^\n]*\n", text)
    end = re.search(r"\*\*\* ?END OF (THE|THIS) PROJECT GUTENBERG", text)
    a = start.end() if start else 0
    b = end.start() if end else len(text)
    return text[a:b]


def tokenize(text):
    """Return (initials uint8 array, char offsets of each word, bool array: word starts a text line)."""
    text = normalise(text)
    inits, offs, linestart = [], [], []
    pos = 0
    for line in text.splitlines(keepends=True):
        first = True
        for m in WORD_RE.finditer(line):
            inits.append(ord(m.group(0)[0].upper()) - 65)
            offs.append(pos + m.start())
            linestart.append(first)
            first = False
        pos += len(line)
    return (np.array(inits, dtype=np.uint8), np.array(offs, dtype=np.int64),
            np.array(linestart, dtype=bool), text)


def load_initials(tid):
    d = np.load(INITIALS / f"{tid}.npz")
    return d["init"], d["off"], d["ls"]


def load_clean_text(tid):
    return (TEXTS / f"{tid}.txt").read_text(encoding="utf-8")


def passage(tid, start_word, n_words, context=0):
    """Return the text of words [start_word, start_word+n_words) of a text."""
    _, off, _ = load_initials(tid)
    text = load_clean_text(tid)
    a = max(0, start_word - context)
    b = min(len(off) - 1, start_word + n_words + context)
    s = off[a]
    e = off[b] if b < len(off) else len(text)
    return " ".join(text[s:e].split())


# ---------------------------------------------------------------- lattice

def load_lattice():
    return json.loads((DATA / "lattice.json").read_text(encoding="utf-8"))


def line_variants(line, primary_only=False):
    """Expand a lattice line into its length variants.

    Returns a list of (variant_name, slots) where slots is a list of letter lists.
    """
    slots = [list(s) for s in line["slots"]]
    if primary_only:
        return [("primary", [[s[0]] for s in slots])]
    out = [("base", slots)]
    for name, spec in (line.get("x_variants") or {}).items():
        if spec is None:
            continue
        idx, letters = spec
        if name == "replace":
            v = [list(s) for s in slots]
            v[idx] = list(letters)
        else:
            v = [list(s) for s in slots]
            v.insert(idx, list(letters))
        out.append(("x_" + name, v))
    for name, idx in (line.get("deletions") or {}).items():
        out += [(vn + "+del_" + name, vs[:idx] + vs[idx + 1:]) for vn, vs in list(out)]
    return out


def primary_string(lattice, keys):
    return "".join("".join(s[0] for s in lattice["lines"][k]["slots"]) for k in keys)
