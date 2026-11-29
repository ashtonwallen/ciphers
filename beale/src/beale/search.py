"""Brute-force book-cipher key search over the corpus (see results/criteria.md).

For every text, cipher and numbering variant, every offset o in a range is tried:
cipher number n -> word n+o. Each decryption is scored with the quadgram model
and compared with the same text decrypted by K shuffled copies of the cipher
(same numbers, random order), which keeps the letter multiset and destroys order.

Per unit (text, cipher, variant, letter mode, scan kind) we keep
    T   = max over offsets of z(o),   z(o) = (S_real(o) - mean_shuf(o)) / sd
    T_j = the same statistic for shuffle j against the other shuffles (null draws).
Results go to results/search/<text_id>.jsonl, one file per text, so runs resume.
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
from multiprocessing import Pool

import numpy as np

from . import ciphers, ngram, text
from .paths import LOG, RESULTS

K = 4
SEED = 1885
HEAD_OFFSETS = (-50, 2000)
CHAPTER_OFFSETS = (-50, 50)
MAX_CHAPTERS = 200
OUT = RESULTS / "search"
CHAPTER = re.compile(
    r"^[ \t]*(?:CHAPTER|Chapter|BOOK|Book|ACT|Act|SCENE|Scene|CANTO|Canto|LETTER|Letter|PART|Part|"
    r"SECTION|Section|PSALM|Psalm|ARTICLE|Article)\b[ \t.]*(?:[IVXLCDM]+|\d+|[A-Z][a-z]+)\b", re.M)
STORE_DECRYPT_Z = 4.0
MIN_KNOWN = 0.0   # secondary run (amendment A3): drop offsets with fewer known letters than this

_logp = None
_stacks = None
_tables = None


def cipher_stacks(names=("B1", "B3", "B2")) -> dict[str, np.ndarray]:
    """Row 0 = real cipher, rows 1..K = fixed random shuffles (same for every text)."""
    rng = np.random.default_rng(SEED)
    out = {}
    for name in names:
        c = np.array(ciphers.load(name, "b2fixed" if name == "B2" else "printed"), np.int32)
        out[name] = np.stack([c] + [rng.permutation(c) for _ in range(K)])
    return out


def _init(out=None, min_known=None):
    global _logp, _stacks, _tables, OUT, MIN_KNOWN
    if out is not None:
        OUT, MIN_KNOWN = out, min_known
    _logp = ngram.load()
    _stacks = cipher_stacks()
    _tables = tables(_logp)


PAD = 64  # sentinel words before the text, so offsets down to -PAD need no clipping


def tables(logp: np.ndarray) -> np.ndarray:
    """27-symbol quadgram table, symbol 26 = unknown letter. Entries with an unknown
    letter are exactly 0; all real log10 probabilities are < 0, so nonzero = known."""
    lp27 = np.zeros((27, 27, 27, 27), np.float32)
    lp27[:26, :26, :26, :26] = logp.reshape(26, 26, 26, 26)
    return lp27.ravel()


def offset_scores(L: np.ndarray, stack: np.ndarray, offsets: np.ndarray, logp: np.ndarray,
                  min_known: float | None = None) -> np.ndarray:
    """S[k, o]: mean quadgram log10 prob of decryption of stack row k at each offset.
    Offsets must satisfy offsets >= -PAD and max(stack) + max(offsets) <= len(L).
    Offsets where less than min_known of the decrypted letters are known get NaN (all rows
    share the same numbers, so the known share is the same for the real and shuffled rows)."""
    min_known = MIN_KNOWN if min_known is None else min_known
    lp27 = _tables if _tables is not None and logp is _logp else tables(logp)
    Lp = np.concatenate([np.full(PAD + 1, 26, np.int32), np.where(L < 0, 26, L).astype(np.int32)])
    out = np.empty((stack.shape[0], len(offsets)), np.float32)
    for a in range(0, len(offsets), 256):
        o = offsets[a:a + 256]
        let = Lp[stack[:, None, :] + (o + PAD)[None, :, None]]   # word n+o is Lp[n+o+PAD]
        pair = let[..., :-1] * 27
        pair += let[..., 1:]
        codes = pair[..., :-2] * 729
        codes += pair[..., 2:]
        vals = lp27[codes]
        cnt = np.count_nonzero(vals, axis=-1)
        tot = vals.sum(-1)
        ok = cnt > 0
        if min_known > 0:
            ok &= ((let[0] != 26).mean(-1) >= min_known)[None, :]
        out[:, a:a + 256] = np.where(ok, tot / np.maximum(cnt, 1), np.nan)
    return out


def unit_stat(S: np.ndarray) -> dict:
    """Max-z statistic for the real row and leave-one-out nulls for the shuffles."""
    valid = ~np.isnan(S).any(0)
    S = S[:, valid]
    if S.shape[1] == 0:
        return {}
    shuf = S[1:]
    mu = shuf.mean(0)
    sd = float(np.sqrt(((shuf - mu) ** 2).sum() / (shuf.size - S.shape[1])))
    if sd == 0:
        return {}
    z = (S[0] - mu) / (sd * np.sqrt(1 + 1 / K))
    tot = shuf.sum(0)
    null_T = [float(((shuf[j] - (tot - shuf[j]) / (K - 1)) / (sd * np.sqrt(1 + 1 / (K - 1)))).max()) for j in range(K)]
    i = int(np.argmax(z))
    return {"T": float(z[i]), "best_i": int(np.flatnonzero(valid)[i]), "score": float(S[0, i]),
            "null_mean_score": float(mu[i]), "sd": sd, "null_T": null_T, "n_offsets": int(S.shape[1])}


def chapter_starts(t: str, v: text.Variant) -> list[int]:
    starts, pos, count = [], 0, 0
    for m in CHAPTER.finditer(t):
        count += len(text.words(t[pos:m.start()], v))
        pos = m.start()
        starts.append(count)
        if len(starts) >= MAX_CHAPTERS:
            break
    return starts


def units(tid: str, t: str):
    """Yield (unit_name, letter_array, offsets) for one text."""
    seen = set()
    base_words = None
    for v in text.VARIANTS:
        ws = text.words(t, v)
        key = hash(tuple(ws))
        if key in seen:
            continue
        seen.add(key)
        if v == text.BASE:
            base_words = ws
        for mode in ("first", "last"):
            L = text.letter_array(ws, mode)
            yield f"{v.name}|{mode}|head", L, np.arange(HEAD_OFFSETS[0], HEAD_OFFSETS[1] + 1)
            if tid in ("pg1", "x:beale_pamphlet_doi"):
                yield f"{v.name}|{mode}|reversed", L[::-1].copy(), np.arange(HEAD_OFFSETS[0], HEAD_OFFSETS[1] + 1)
    L = text.letter_array(base_words, "first")
    for c, s in enumerate(chapter_starts(t, text.BASE)):
        if s > 0:
            yield f"{text.BASE.name}|first|chapter{c}@{s}", L, np.arange(s + CHAPTER_OFFSETS[0], s + CHAPTER_OFFSETS[1] + 1)


def search_text(item) -> tuple[str, int]:
    tid, title, t = item
    out = OUT / f"{tid.replace(':', '_')}.jsonl"
    if out.exists():
        return tid, -1
    rows = []
    for uname, L, offsets in units(tid, t):
        for cname, stack in _stacks.items():
            mx = int(stack[0].max())
            offs = offsets[offsets <= len(L) - mx]   # whole cipher must fall inside the text
            if len(L) < mx or len(offs) == 0:
                continue
            r = unit_stat(offset_scores(L, stack, offs, _logp))
            if not r:
                continue
            o = int(offs[r.pop("best_i")])
            row = {"text": tid, "title": title[:120], "cipher": cname, "unit": uname, "n_words": len(L),
                   "offset": o, **r}
            if r["T"] >= STORE_DECRYPT_Z:
                row["decrypt"] = text.decode(stack[0], L, o)
            rows.append(row)
    tmp = out.with_suffix(".tmp")
    tmp.write_text("".join(json.dumps(r) + "\n" for r in rows))
    tmp.replace(out)
    return tid, len(rows)


def log(msg: str) -> None:
    with open(LOG, "a", encoding="utf8") as f:
        f.write(f"- {time.strftime('%Y-%m-%d %H:%M:%S')} {msg}\n")


def run(workers: int | None = None, limit: int | None = None, only: list[str] | None = None,
        out=None, min_known: float = 0.0) -> None:
    from . import corpus
    out = out or OUT
    out.mkdir(parents=True, exist_ok=True)
    workers = workers or max(1, (os.cpu_count() or 2) - 2)
    done_before = len(list(out.glob("*.jsonl")))
    log(f"search start ({out.name}, min known letters {min_known:.0%}): {done_before} texts already done, {workers} workers")

    def items():
        for n, it in enumerate(corpus.iter_texts()):
            if limit is not None and n >= limit:
                return
            if only and it[0] not in only:
                continue
            if (out / f"{it[0].replace(':', '_')}.jsonl").exists():
                continue
            yield it

    t0, n = time.time(), 0
    with Pool(workers, initializer=_init, initargs=(out, min_known)) as pool:
        for tid, nrows in pool.imap_unordered(search_text, items(), chunksize=1):
            n += 1
            if n % 100 == 0:
                msg = f"search progress: {n} new texts in {time.time() - t0:.0f}s"
                print(msg, flush=True)
                log(msg)
    log(f"search finished ({out.name}): {n} new texts this run, {len(list(out.glob('*.jsonl')))} total")


if __name__ == "__main__":
    run(limit=int(sys.argv[1]) if len(sys.argv) > 1 else None)
