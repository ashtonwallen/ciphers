"""Run the whole Beale pipeline. Every stage is skipped if its output exists,
so an interrupted run resumes where it stopped.  `--force STAGE` reruns one stage.

    uv run python run_all.py            # everything
    uv run python run_all.py --force search
"""
from __future__ import annotations

import argparse
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from beale import (analyze, confirm, corpus, doi, gillogly, ngram, profile, report,  # noqa: E402
                   search, transcriptions, validate)
from beale.paths import CORPUS, RESULTS  # noqa: E402


def sample_texts(n: int, seed: int, min_words: int = 6000) -> list[tuple[str, str]]:
    """A reproducible random sample of corpus texts (for simulations, not the search)."""
    items = [(tid, t) for tid, _, t in corpus.iter_texts() if tid.startswith("pg")]
    random.Random(seed).shuffle(items)
    out = []
    for tid, t in items:
        if len(t.split()) >= min_words:
            out.append((tid, t))
        if len(out) >= n:
            break
    return out


STAGES = [
    ("transcriptions", RESULTS.parent / "data" / "raw" / "transcription_diffs.json", transcriptions.main),
    ("b2", RESULTS / "b2_reproduction.json", doi.main),
    ("gillogly", RESULTS / "gillogly.json", gillogly.main),
    ("corpus", CORPUS / "manifest.csv", lambda: (corpus.fetch_extra(), corpus.download(8))),
    ("ngram", ngram.MODEL, ngram.train),
    ("profile", RESULTS / "profile.json", lambda: profile.main([t for _, t in sample_texts(400, 11)])),
    ("search", RESULTS / "search" / ".complete", lambda: (search.run(), (RESULTS / "search" / ".complete").touch())),
    ("injection", RESULTS / "injection.json", lambda: validate.main(sample_texts(600, 12, 9000))),
    # secondary, exploratory run (criteria.md amendment A3): only offsets with >= 90% known letters
    ("search_known90", RESULTS / "search_known90" / ".complete",
     lambda: (search.run(out=RESULTS / "search_known90", min_known=0.9), (RESULTS / "search_known90" / ".complete").touch())),
    ("injection_known90", RESULTS / "injection_known90.json",
     lambda: validate.main(sample_texts(600, 12, 9000), min_known=0.9, out_name="injection_known90.json")),
    ("analyze", None, lambda: (analyze.main(), analyze.main("search_known90", "summary_known90.json"))),  # always: cheap
    ("confirm_known90", None, confirm.main),  # always: rescores the secondary run's units above tau
    ("report", None, report.main),
]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", nargs="*", default=[], help="stages to rerun even if their output exists")
    args = ap.parse_args()
    for name, out, fn in STAGES:
        if out is not None and out.exists() and name not in args.force and "all" not in args.force:
            print(f"[skip] {name}: {out.name} exists")
            continue
        print(f"[run ] {name}", flush=True)
        t0 = time.time()
        fn()
        search.log(f"stage {name} done in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
