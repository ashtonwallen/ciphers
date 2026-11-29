"""English quadgram model used to score decryptions.

Trained on a fixed, deterministic slice of the corpus (texts whose Gutenberg id
is 7 mod 20, up to 300 texts, 300k letters each), with add-0.5 smoothing.
Score of a decryption = mean log10 P(quadgram) over all quadgrams made of four
known letters.
"""
from __future__ import annotations

import gzip

import numpy as np

from .paths import CORPUS, DATA

MODEL = DATA / "model" / "quadgram_log10.npy"


def train(max_texts: int = 300, per_text: int = 300_000) -> np.ndarray:
    from . import corpus
    counts = np.zeros(26 ** 4, np.int64)
    used = []
    for tid, title, t in corpus.iter_texts():
        if not tid.startswith("pg") or int(tid[2:]) % 20 != 7:
            continue
        s = np.frombuffer("".join(c for c in t.lower() if "a" <= c <= "z")[:per_text].encode(), np.uint8) - 97
        s = s.astype(np.int64)
        if len(s) < 4:
            continue
        codes = ((s[:-3] * 26 + s[1:-2]) * 26 + s[2:-1]) * 26 + s[3:]
        counts += np.bincount(codes, minlength=26 ** 4)
        used.append(tid)
        if len(used) >= max_texts:
            break
    logp = np.log10((counts + 0.5) / (counts.sum() + 0.5 * 26 ** 4)).astype(np.float32)
    MODEL.parent.mkdir(parents=True, exist_ok=True)
    np.save(MODEL, logp)
    (MODEL.parent / "training_texts.txt").write_text("\n".join(used))
    return logp


def load() -> np.ndarray:
    return np.load(MODEL)


def score(s: str, logp: np.ndarray) -> float:
    a = np.array([ord(c) - 97 if "a" <= c <= "z" else -1 for c in s])
    if len(a) < 4:
        return float("nan")
    q = np.lib.stride_tricks.sliding_window_view(a, 4)
    ok = (q >= 0).all(1)
    codes = ((q[:, 0] * 26 + q[:, 1]) * 26 + q[:, 2]) * 26 + q[:, 3]
    return float(logp[codes[ok]].mean()) if ok.any() else float("nan")
