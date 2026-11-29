"""Reproduce the B2 decryption with the Declaration of Independence.

Three key texts are compared:
  * the Declaration as printed in the 1885 pamphlet, numbered mechanically;
  * the same text numbered by the pamphlet's own printed word counts "(N)";
  * a standard modern text (Project Gutenberg #1), numbered mechanically.
"""
from __future__ import annotations

import difflib
import json
import re

from . import ciphers, text
from .paths import RAW, RESULTS

HYPH = text.Variant(hyphen="split")
PAMPHLET = RAW / "wikisource" / "beale_papers.txt"
GUTENBERG = RAW / "doi" / "gutenberg_pg1.txt"


def pamphlet_doi_raw() -> str:
    lines = PAMPHLET.read_text(encoding="utf8").splitlines()
    start = next(i for i, l in enumerate(lines) if l.strip() == "Declaration of Independence.")
    end = next(i for i, l in enumerate(lines) if "our sacred honor" in l and i > start)
    body = "\n".join(lines[start + 1:end + 1])
    body = re.sub(r"\.mw-parser-output[^\n]*?\}(?=\d)", "", body)  # inline CSS from the parse
    body = re.sub(r"^\.mw-parser-output.*$", "", body, flags=re.M)
    return body.replace("​", "")


def pamphlet_doi() -> tuple[list[str], dict[int, int]]:
    """Words of the pamphlet DOI and the printed checkpoints {printed_count: words_so_far}.

    A bare number before a word ("1 When, 2 in") labels the next word; a number in
    parentheses ("(20)") labels the word just before it.
    """
    raw = pamphlet_doi_raw()
    ws: list[str] = []
    checkpoints: list[tuple[int, int]] = []
    for tok in raw.split():
        m = re.fullmatch(r"(\()?(\d+)(\))?[.,;:]?", tok)
        if m:
            n = int(m.group(2))
            checkpoints.append((n, len(ws) + (0 if m.group(1) else 1)))
            continue
        ws.extend(text.words(tok, HYPH))
    return ws, checkpoints


def gutenberg_doi() -> list[str]:
    raw = GUTENBERG.read_text(encoding="utf8")
    start = raw.index("When in the Course")
    end = raw.index("our sacred Honor") + len("our sacred Honor")
    return text.words(raw[start:end], HYPH)


def printed_numbering(ws: list[str], checkpoints: list[tuple[int, int]]) -> list[str]:
    """Re-number words so each printed checkpoint holds: word at mechanical index k gets
    Beale number n.  Between checkpoints the local count runs mechanically, so a block
    the printer counted as zero words (e.g. a repeated '(480)') shadows the earlier words."""
    beale: dict[int, str] = {}
    prev_n, prev_k = 0, 0
    for n, k in checkpoints + [(10**9, len(ws))]:
        for j in range(prev_k, min(k, len(ws))):
            num = n - (k - 1 - j) if n < 10**9 else prev_n + (j - prev_k) + 1
            beale[num] = ws[j]
        prev_n, prev_k = n, k
    top = max(beale)
    return [beale.get(i, "") for i in range(1, top + 1)]


# Edits to the pamphlet's Declaration that make mechanical counting reproduce every
# printed "(N)" checkpoint.  Each is (words_before, old, new); context makes it unique.
COUNT_EDITS = [
    (["evinces"], ["a", "design"], ["design"]),
    (["in", "the"], ["meantime"], ["mean", "time"]),
    (["without"], ["the", "consent"], ["consent"]),
    (["giving"], ["his", "assent"], ["assent"]),
    (["people"], "He has refused for a long time after such dissolutions".split(), []),
]
# Edits justified only by the B2 plaintext (not by the printed counts).
LETTER_EDITS = [(["certain"], ["inalienable"], ["unalienable"])]
# Beale's arbitrary assignments: word number -> letter.
SPECIAL_LETTERS = {811: "y", 1005: "x"}


def apply_edits(ws: list[str], edits) -> list[str]:
    ws = list(ws)
    low = [w.lower() for w in ws]
    for before, old, new in edits:
        pat = [w.lower() for w in before + old]
        hits = [i for i in range(len(low)) if low[i:i + len(pat)] == pat]
        assert len(hits) == 1, (before, old, hits)
        i = hits[0] + len(before)
        ws[i:i + len(old)] = new
        low[i:i + len(old)] = [w.lower() for w in new]
    return ws


def beale_key() -> tuple[list[str], dict[int, str], list]:
    """The calibrated Beale Declaration: (words numbered from 1, letter overrides, unmet checkpoints)."""
    ws, cps = pamphlet_doi()
    edited = apply_edits(ws, COUNT_EDITS)
    # Checkpoint n must sit right after word n of the edited text.
    orig_to_edited = _index_map(ws, edited)
    unmet = [(n, orig_to_edited.get(k)) for n, k in cps if orig_to_edited.get(k) != n]
    return apply_edits(edited, LETTER_EDITS), dict(SPECIAL_LETTERS), unmet


def _index_map(a: list[str], b: list[str]) -> dict[int, int]:
    """Map 'number of words before position' in a to the same in b, via alignment."""
    sm = difflib.SequenceMatcher(a=[w.lower() for w in a], b=[w.lower() for w in b], autojunk=False)
    m = {}
    for blk in sm.get_matching_blocks():
        for t in range(blk.size + 1):
            m[blk.a + t] = blk.b + t
    return m


def key_letters(ws: list[str], special: dict[int, str]):
    arr = text.letter_array(ws)
    for n, c in special.items():
        arr[n - 1] = ord(c) - 97
    return arr


def match_fraction(decoded: str, plain: str) -> float:
    sm = difflib.SequenceMatcher(a=decoded, b=plain, autojunk=False)
    return sum(b.size for b in sm.get_matching_blocks()) / len(plain)


def main() -> dict:
    b2 = ciphers.load("B2", "b2fixed")
    plain = ciphers.b2_plaintext()
    ws_p, cps = pamphlet_doi()
    mismatched = [(n, k) for n, k in cps if n != k]
    keys = {
        "pamphlet_mechanical": ws_p,
        "pamphlet_printed_counts": printed_numbering(ws_p, cps),
        "gutenberg_mechanical": gutenberg_doi(),
    }
    bk, special, unmet = beale_key()
    keys["beale_calibrated"] = bk
    out = {"unmet_checkpoints_after_edits": unmet, "checkpoints_total": len(cps), "checkpoints_off": mismatched[:50], "keys": {}}
    for name, ws in keys.items():
        arr = key_letters(ws, special) if name == "beale_calibrated" else text.letter_array(ws)
        dec = text.decode(b2, arr)
        errs = [i for i, (d, p) in enumerate(zip(dec, plain)) if d != p]
        out["keys"][name] = {"n_words": len(ws), "decoded": dec, "exact_matches": len(b2) - len(errs),
                             "errors_at": errs, "match_fraction": round(match_fraction(dec, plain), 4)}
        print(f"{name:26s} words={len(ws):5d} exact={len(b2)-len(errs)}/{len(b2)}")
    (RESULTS / "b2_reproduction.json").write_text(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    main()
