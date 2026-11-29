"""Build English letter n-gram tables (log10 probabilities) for the solvers.

Corpus: the cleaned Project Gutenberg texts already downloaded by the sibling tamam-shud project
(../tamam-shud/data/texts/*.txt, not *.raw.txt). 71 public-domain English texts,
mostly 1900-1940 prose, verse and pulp fiction. Letters only, word breaks removed (the Zodiac ciphers
have no word breaks).

Writes data/ngrams.npz with q4 (26^4) and q3 (26^3) log10 tables and letter frequencies.
"""
import glob
import re
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
CORPUS = Path("../tamam-shud/data/texts")
OUT = ROOT / "data" / "ngrams.npz"


def main():
    c4 = np.zeros(26 ** 4)
    c3 = np.zeros(26 ** 3)
    c1 = np.zeros(26)
    files = [f for f in glob.glob(str(CORPUS / "*.txt")) if not f.endswith(".raw.txt")]
    nletters = 0
    for f in files:
        t = re.sub(r"[^A-Z]", "", open(f, encoding="utf-8", errors="ignore").read().upper())
        x = np.frombuffer(t.encode(), np.uint8).astype(np.int64) - 65
        nletters += len(x)
        c1 += np.bincount(x, minlength=26)
        c3 += np.bincount((x[:-2] * 26 + x[1:-1]) * 26 + x[2:], minlength=26 ** 3)
        c4 += np.bincount(((x[:-3] * 26 + x[1:-2]) * 26 + x[2:-1]) * 26 + x[3:], minlength=26 ** 4)
    floor = 0.01
    q4 = np.log10(np.where(c4 > 0, c4, floor) / c4.sum()).astype(np.float32)
    q3 = np.log10(np.where(c3 > 0, c3, floor) / c3.sum()).astype(np.float32)
    np.savez_compressed(OUT, q4=q4, q3=q3, p1=(c1 / c1.sum()).astype(np.float64))
    print(f"{len(files)} texts, {nletters:,} letters -> {OUT}")


if __name__ == "__main__":
    main()
