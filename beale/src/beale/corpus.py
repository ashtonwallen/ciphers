"""Build the key-text corpus: Project Gutenberg texts available before 1885 plus
hand-collected founding / Virginia documents (data/corpus/extra/*.txt).

Downloads are resumable: existing files are skipped. Every text is logged in
data/corpus/manifest.csv.
"""
from __future__ import annotations

import csv
import gzip
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

from . import catalog
from .paths import CORPUS

MIRROR = "https://mirror.csclub.uwaterloo.ca/gutenberg"
GUT = CORPUS / "gutenberg"
EXTRA = CORPUS / "extra"
MANIFEST = CORPUS / "manifest.csv"
UA = {"User-Agent": "beale-research/0.1 (one-off academic corpus; polite rate)"}

WHITELIST = {
    2: "US Bill of Rights", 5: "US Constitution", 10: "KJV Bible", 30: "KJV Bible complete",
    10900: "KJV Bible", 124: "Apocrypha (KJV)", 10000: "Magna Carta", 4901: "Mother Goose",
    22487: "Journal of a Young Lady of Virginia, 1782", 22594: "Colonial Records of Virginia (1874)",
    19447: "Morals and Dogma (1871)", 36181: "Three Charters of the Virginia Company 1606-1621",
    52203: "Comic Almanack v1 (1835-43)", 52204: "Comic Almanack v2 (1844-53)",
    **{i: "KJV single book" for i in range(8001, 8067)},
}

START = re.compile(r"\*\*\* ?START OF (THE|THIS) PROJECT GUTENBERG[^\n]*\n", re.I)
END = re.compile(r"\*\*\* ?END OF (THE|THIS) PROJECT GUTENBERG", re.I)


def strip_gutenberg(t: str) -> str:
    m = START.search(t)
    if m:
        t = t[m.end():]
    m = END.search(t)
    if m:
        t = t[:m.start()]
    return t


def mirror_dir(i: int) -> str:
    """Directory of book i in the standard Gutenberg mirror tree: 1400 -> 1/4/0/1400."""
    s = str(i)
    return f"{MIRROR}/{'/'.join(s[:-1]) if len(s) > 1 else '0'}/{s}/"


def _pick_file(session: requests.Session, i: int) -> tuple[str, str] | None:
    """(url, encoding) of the best plain-text file in book i's mirror directory."""
    r = session.get(mirror_dir(i), headers=UA, timeout=60)
    if r.status_code == 404:
        return None
    r.raise_for_status()
    names = set(re.findall(r'href="([^"/]+\.txt)"', r.text))
    for name, enc in ((f"{i}-0.txt", "utf-8"), (f"{i}.txt", "latin-1"), (f"{i}-8.txt", "latin-1")):
        if name in names:
            return mirror_dir(i) + name, enc
    return None


def fetch(i: int, session: requests.Session) -> tuple[int, str, int]:
    out = GUT / f"{i}.txt.gz"
    if out.exists():
        return i, "cached", out.stat().st_size
    err = ""
    for attempt in range(3):
        try:
            picked = _pick_file(session, i)
            if picked is None:
                return i, "missing", 0
            url, enc = picked
            r = session.get(url, headers=UA, timeout=120)
            r.raise_for_status()
            r.encoding = enc
            tmp = out.with_suffix(".tmp")
            with gzip.open(tmp, "wt", encoding="utf8") as f:
                f.write(r.text)
            tmp.replace(out)
            time.sleep(0.05)
            return i, "ok", out.stat().st_size
        except requests.RequestException as e:
            err = str(e)
            time.sleep(2 * (attempt + 1))
    return i, f"error: {err[:80]}", 0


def download(workers: int = 6) -> None:
    GUT.mkdir(parents=True, exist_ok=True)
    entries = catalog.select(WHITELIST)
    session = requests.Session()
    status = {}
    with ThreadPoolExecutor(workers) as ex:
        for n, (i, st, size) in enumerate(ex.map(lambda e: fetch(e.id, session), entries), 1):
            status[i] = (st, size)
            if n % 250 == 0:
                print(f"{n}/{len(entries)}", flush=True)
    with open(MANIFEST, "w", newline="", encoding="utf8") as f:
        w = csv.writer(f)
        w.writerow(["source", "id", "title", "authors", "rule", "note", "status", "gz_bytes"])
        for e in entries:
            st, size = status[e.id]
            w.writerow(["gutenberg", e.id, e.title, e.authors, e.rule, WHITELIST.get(e.id, ""), st, size])
        for p in sorted(EXTRA.glob("*.txt")):
            w.writerow(["extra", p.stem, p.stem, "", "extra", "", "ok", p.stat().st_size])
    print("done", {s: sum(1 for v in status.values() if v[0] == s) for s in {v[0] for v in status.values()}})


AVALON_LIST = CORPUS.parent / "raw" / "avalon" / "avalon_docs.json"
WIKISOURCE_EXTRA = {
    "va_constitution_1830": "Constitution of Virginia (1830)",
    "va_constitution_1851": "Constitution of Virginia (1851)",
    "va_constitution_1864": "Constitution of Virginia (1864)",
    "va_constitution_1870": "Constitution of Virginia (1870)",
    "articles_of_confederation": "Articles of Confederation",
}


def _html_to_text(h: str) -> str:
    import html as _h
    h = re.sub(r"(?is)<(script|style|head).*?</\1>", " ", h)
    h = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</h\d>|</li>|</tr>", "\n", h)
    return _h.unescape(re.sub(r"<[^>]+>", " ", h))


def fetch_extra() -> None:
    """Avalon Project documents (17th c. to 1884) and a few Wikisource texts."""
    import json
    EXTRA.mkdir(parents=True, exist_ok=True)
    s = requests.Session()
    for url, label in json.loads(AVALON_LIST.read_text()).items():
        stem = "avalon_" + url.rsplit("/", 2)[-2][:4] + "_" + Path(url).stem
        out = EXTRA / f"{stem}.txt"
        if out.exists():
            continue
        try:
            r = s.get(url, headers=UA, timeout=60)
            r.raise_for_status()
        except requests.RequestException:
            continue
        t = _html_to_text(r.content.decode("latin-1"))
        # Drop Avalon's navigation chrome: keep text between the first and last long paragraphs.
        lines = [l.strip() for l in t.splitlines() if l.strip()]
        body = [l for l in lines if len(l.split()) > 3 and "Avalon" not in l and "Yale" not in l]
        out.write_text(label + "\n\n" + "\n".join(body), encoding="utf8")
        time.sleep(0.3)
    for stem, title in WIKISOURCE_EXTRA.items():
        out = EXTRA / f"{stem}.txt"
        if out.exists():
            continue
        r = s.get("https://en.wikisource.org/w/api.php", headers=UA, timeout=60, params={
            "action": "parse", "page": title, "prop": "text", "format": "json", "formatversion": 2, "redirects": 1})
        d = r.json()
        if "parse" in d:
            out.write_text(title + "\n\n" + _html_to_text(d["parse"]["text"]), encoding="utf8")
    from . import doi
    (EXTRA / "beale_pamphlet_doi.txt").write_text(" ".join(doi.beale_key()[0]), encoding="utf8")


def iter_texts():
    """Yield (text_id, title, text) for every usable corpus text."""
    with open(MANIFEST, encoding="utf8", newline="") as f:
        for r in csv.DictReader(f):
            if r["status"] not in ("ok", "cached"):
                continue
            if r["source"] == "gutenberg":
                with gzip.open(GUT / f"{r['id']}.txt.gz", "rt", encoding="utf8") as g:
                    yield f"pg{r['id']}", r["title"], strip_gutenberg(g.read())
            else:
                yield f"x:{r['id']}", r["title"], (EXTRA / f"{r['id']}.txt").read_text(encoding="utf8")


if __name__ == "__main__":
    if sys.argv[1:] == ["extra"]:
        fetch_extra()
        sys.exit()
    download(int(sys.argv[1]) if len(sys.argv) > 1 else 6)
