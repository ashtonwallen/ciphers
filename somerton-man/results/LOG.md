# Progress log

- 2026-11-04: Created project. Transcriptions gathered from 5 sources -> data/transcriptions.md, data/lattice.json.
- 2026-11-04: Wrote results/criteria.md (pre-registration) BEFORE any corpus download or search.
- 2026-11-04: Downloaded 71 PG texts (data/sources.json). Dropped 17424 (Navy Hymn): the PG file is a 45-word music stub.
- 2026-11-04: baseline.py done. log10 LR(initials:letters) = +5.55 (main code), code at 77th pct of initials-generated strings, above 100% of letters-generated.
- 2026-11-04: other.py done. No mnemonic sequence overlaps the code beyond chance (longest run 2).
- 2026-11-04: Deviation (allowed by criteria): N_null raised 200 -> 500 before seeing any search result. search.py + cipher.py running.
- 2026-11-05: search.py (500 nulls, 747 s) done. All 8 pre-registered metrics are noise (fw p 0.61-0.88). Exploratory H_L5/G_L5
  in FitzGerald #246 has fw p ~0.015: a 9/13 match in FitzGerald's prose introduction that needs the V reading; primary-reading fw p 0.08. Not a finding.
- 2026-11-05: cipher.py done. Substitution at the 40th pct of the null (low power: 31% recovery on controls). Transposition below all positive controls.
- 2026-11-05: Correction: the code has one E, so the analytic statistic is now P(<=1 E in 44) = 0.018 (code fixed, cipher.json patched without a rerun).
- 2026-11-05: summarize.py and REPORT.md written. run_all.py has not been run end to end in one go: each step was run separately.
- Next ideas if resuming: add hymnals/BCP 1662 if an openly licensed text is found; test function-word-skipping initialisms.
