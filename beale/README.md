# Beale ciphers: brute-force key search with controls

A reproducible test of whether Beale ciphers 1 and 3 (B1, B3) are book ciphers keyed to any text a 19th-century
author could plausibly have used. The test is calibrated on cipher 2 (B2), which is keyed to the Declaration of
Independence.

**Read `results/REPORT.md` for the findings.** `results/criteria.md` is the pre-registration and `LOG.md` is the
run log.

## Layout

```
data/
  raw/                 downloaded sources, kept as fetched (untrusted data; parsed, never executed)
  ciphers/             reconciled ciphers: b1.txt, b2.txt (as printed), b2_b2fixed.txt, b3.txt, B2 plaintext
  transcriptions.md    the sources and how every disagreement was settled against the 1885 scan
  corpus/              manifest.csv (every text, title, author, selection rule), gutenberg/*.txt.gz, extra/*.txt
  model/               quadgram model and the list of texts it was trained on
src/beale/
  transcriptions.py    parse and diff the three transcriptions
  text.py              word numbering variants (hyphens, contractions, numerals; first/last letter)
  doi.py               B2 reproduction and the calibrated Beale Declaration key
  gillogly.py          alphabetical-run test of B1 with the Declaration
  profile.py           cipher profile statistics vs simulated genuine book ciphers
  catalog.py corpus.py corpus selection (pre-1885 rule) and download
  ngram.py             quadgram scoring model
  search.py            the key search (resumable, one result file per text)
  validate.py          injection test: synthetic damaged ciphers -> detection power
  analyze.py           pooled-null thresholds, ranked tables
  report.py, report_template.md   writes results/REPORT.md
run_all.py             the whole pipeline
results/               criteria.md, REPORT.md, *.json, search/*.jsonl (primary run),
                       search_known90/*.jsonl and *_known90.json (secondary run, amendment A3)
LOG.md                 timestamped progress log (appended by every stage)
```

## Rerun

Requires [uv](https://docs.astral.sh/uv/) and Python 3.15.

```bash
uv run python run_all.py
```

Every stage skips itself when its output exists, so an interrupted run resumes where it stopped (the search keeps
one file per text). Rerun a stage with `--force`, e.g. `uv run python run_all.py --force search analyze report`.
The full search takes about 3 hours on 8 cores. The corpus download (about 1.3 GB compressed) comes from the
University of Waterloo Project Gutenberg mirror.
