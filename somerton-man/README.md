# Tamam Shud code: a controlled test of the initialism hypothesis

This project tests whether the five pencilled lines found in the Somerton Man's *Rubaiyat* (Adelaide, 1948; the man was
identified in 2022 as Carl "Charles" Webb) are the initial letters of words in a known text. It searches a
5.3-million-word public-domain corpus. Every result is compared with matched random controls.

**Read `results/REPORT.md` first.** The pre-registered criteria are in `results/criteria.md`, written before any
search was run. The progress log is `results/LOG.md`.

## Layout

```
data/
  transcriptions.md   sources for the code, every disputed character, line-structure assumptions
  lattice.json        machine-readable lattice of readings
  sources.json        Project Gutenberg texts used (ids, categories)
  texts/, initials/   downloaded texts and their word-initial arrays (generated)
  models.npz, quadgrams.npy   frequency models from the 1930-31 baseline corpus (generated)
src/
  common.py     tokenising, lattice expansion
  fetch.py      download + preprocess (skips existing files)
  baseline.py   step 4: frequency models, likelihood ratios, nulls
  search.py     steps 5 & 7: corpus search with matched null lattices, z-scores, family-wise p
  cipher.py     step 8: substitution / transposition hill-climbing vs null and positive control
  other.py      step 8: mnemonic sequences and notation conventions
  summarize.py  tables (results/top_hits.md), labels, figures
results/        criteria, log, report, JSON outputs, figures
run_all.py      one command for the whole pipeline
```

## Reproduce

Needs [uv](https://docs.astral.sh/uv/). From this folder:

```bash
uv run python run_all.py
```

The default is 500 null lattices (about 15 minutes on 8 cores, plus about 10 for the cipher tests). For a quick
smoke test, pass a smaller number: `uv run python run_all.py 20`. All randomness is seeded (1948).

All texts are public domain (Project Gutenberg). No copyrighted material is downloaded.
