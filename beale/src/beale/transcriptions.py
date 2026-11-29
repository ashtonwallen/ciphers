"""Parse the raw cipher transcriptions, diff them and write the reconciled ciphers.

Raw sources live in data/raw/ and are treated as untrusted data: they are only
read with regexes, never executed.
"""
from __future__ import annotations

import difflib
import json
import re
from pathlib import Path

from .paths import DATA, RAW

NUM_LIST = re.compile(r"\d+(?:\s*,\s*\d+){100,}")


def _ints(s: str) -> list[int]:
    return [int(x) for x in re.findall(r"\d+", s)]


def _by_first(lists: list[list[int]]) -> dict[str, list[int]]:
    """Label number lists as B1/B2/B3 by their well-known opening numbers."""
    heads = {"B1": [71, 194, 38], "B2": [115, 73, 24], "B3": [317, 8, 92]}
    out = {}
    for lst in lists:
        for name, head in heads.items():
            if lst[:3] == head:
                out[name] = lst
    return out


def parse_wikisource() -> dict[str, list[int]]:
    text = (RAW / "wikisource" / "beale_papers.txt").read_text(encoding="utf8")
    return _by_first([_ints(m.group()) for m in NUM_LIST.finditer(text)])


def parse_skro() -> dict[str, list[int]]:
    text = (RAW / "skro" / "B_Data.pm").read_text(encoding="utf8")
    body = text.split("sub get_beale_cyphertexts", 1)[1].split("sub ", 1)[0]
    return _by_first([_ints(m.group(1)) for m in re.finditer(r"\[([\d,\s]+)\]", body)])


def parse_holarchic() -> dict[str, list[int]]:
    text = (RAW / "holarchic" / "beale.py").read_text(encoding="utf8")
    out = {}
    for name in ("B1", "B2", "B3"):
        m = re.search(rf"^{name}: tuple\[int, \.\.\.\] = \(([\d,\s]+)\)", text, re.M)
        out[name] = _ints(m.group(1))
    return out


SOURCES = {
    "wikisource": parse_wikisource,
    "skro": parse_skro,
    "holarchic": parse_holarchic,
}


def diff(a: list[int], b: list[int]) -> list[dict]:
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    return [
        {"op": op, "a_pos": i1 + 1, "a": a[i1:i2], "b_pos": j1 + 1, "b": b[j1:j2],
         "context": a[max(0, i1 - 3):i2 + 3]}
        for op, i1, i2, j1, j2 in sm.get_opcodes() if op != "equal"
    ]


def main() -> None:
    parsed = {src: fn() for src, fn in SOURCES.items()}
    report = {}
    for cipher in ("B1", "B2", "B3"):
        lens = {src: len(p[cipher]) for src, p in parsed.items()}
        pairs = {}
        names = list(parsed)
        for i, s in enumerate(names):
            for t in names[i + 1:]:
                pairs[f"{s} vs {t}"] = diff(parsed[s][cipher], parsed[t][cipher])
        report[cipher] = {"lengths": lens, "diffs": pairs}
    out = DATA / "raw" / "transcription_diffs.json"
    out.write_text(json.dumps(report, indent=1))
    for c, r in report.items():
        print(c, r["lengths"])
        for k, d in r["diffs"].items():
            for e in d:
                print("  ", k, e["op"], "pos", e["a_pos"], e["a"], "->", e["b"], "ctx", e["context"])


if __name__ == "__main__":
    main()
