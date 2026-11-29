"""Download the Project Gutenberg texts in data/sources.json and convert them to initial-letter arrays.

Already-downloaded files are skipped, so a rerun works offline.
"""
import sys
import time
import urllib.request

import numpy as np

from common import INITIALS, TEXTS, strip_gutenberg, text_ids, tokenize

URLS = ["https://www.gutenberg.org/cache/epub/{id}/pg{id}.txt",
        "https://www.gutenberg.org/files/{id}/{id}-0.txt"]


def download(tid):
    raw = TEXTS / f"{tid}.raw.txt"
    if raw.exists():
        return raw.read_text(encoding="utf-8")
    last = None
    for u in URLS:
        try:
            req = urllib.request.Request(u.format(id=tid), headers={"User-Agent": "tamam-shud-research/1.0"})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read().decode("utf-8", errors="replace")
            raw.write_text(data, encoding="utf-8")
            time.sleep(1.5)
            return data
        except Exception as e:  # try next URL form
            last = e
    raise RuntimeError(f"could not download {tid}: {last}")


def main():
    TEXTS.mkdir(parents=True, exist_ok=True)
    INITIALS.mkdir(parents=True, exist_ok=True)
    failed = []
    for cat, tid, label in text_ids(include_baseline=True):
        npz = INITIALS / f"{tid}.npz"
        if npz.exists() and (TEXTS / f"{tid}.txt").exists():
            continue
        try:
            body = strip_gutenberg(download(tid))
        except RuntimeError as e:
            print(e, file=sys.stderr)
            failed.append(tid)
            continue
        init, off, ls, clean = tokenize(body)
        (TEXTS / f"{tid}.txt").write_text(clean, encoding="utf-8")
        np.savez_compressed(npz, init=init, off=off, ls=ls)
        print(f"{cat:12s} {tid:>6s} {len(init):>8d} words  {label}")
    if failed:
        print("FAILED:", failed, file=sys.stderr)


if __name__ == "__main__":
    main()
