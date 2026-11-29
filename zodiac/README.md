# Zodiac Killer

Who the Zodiac was, judged on hard evidence only, and honest computer attempts on his two unsolved ciphers. Started 2026-11-26.

## Headline

**Public evidence doesn't support naming anyone.** Best estimate: a man never publicly named (~85-90%).

- **Arthur Leigh Allen** is still the most-cited suspect and the only one ever tested properly. He failed every test: Stine cab prints, the 1974 palm print, handwriting (both hands), 2002 partial DNA. He was 6'1", ~241 lb and balding; three scenes describe a man about 5'8"-5'10", heavy, with hair. About 3%.
- **Gaikowski** and **Kane**: about 2% each. Never compared to prints or handwriting. Support is an informant, a voice opinion decades later, and a photo pick 22 years on.
- **Poste** (Case Breakers), **Van Best**, **Tarrance**, **Margolis/"Merrill"** (Baber, 2025): each has a specific contrary fact or rests on cipher readings that mean nothing.
- Every named suspect is dead. Case is open (FBI and SFPD, 2020 and 2021).
- What would actually settle it: the 39 unidentified latent prints and envelope DNA, compared with prints on file for untested men such as Doerr, or by genealogy.

Full matrix: `notes/01_suspect_matrix.md`.

## Ciphers

Z408 (1969) and Z340 (solved Dec 2020) are done. Neither names anyone.

**Z13 ("My name is").** Read literally, its repeats are a strong filter: 21 of 78 million census first+last names of 13 letters fit. **No suspect's name fits.** Every published name "solution" loosens the reading. If letters may be rearranged, about 1 random name in 8 fits. That is the only way "Marvin Merrill" fits, so it's worth nothing as evidence. `notes/03_z13.md`.

**Z32 (map code).** 29 distinct glyphs in 32, so it can't be simple substitution. About 1 in 3,500 English sentences fit its repeats; 7,548 distinct passages in a 28-million-letter corpus do. Penn's radian angle measures 60.5°, not 57.3°, and random sites do as well 31% of the time. `notes/04_z32.md`.

**Solver tests.** The homophonic solver cracks the real Z408 from scratch (96% of letters) and 340-letter controls, so it works. At 200 letters and under, its wrong answer outscores the true plaintext in every trial, so no score can find the truth. Its Z13 and Z32 output ("OFTHEREMENTOM") is no better than for random patterns. That's noise. `notes/05_solver_tests.md`.

Neither the Z408 nor the Z340 key carries over to Z13 or Z32: zero corpus passages agree with either.

Other puzzles and disputed cases (Halloween card, Berryessa door, Bates and the Riverside letters, Lass, 1974/1978 letters): `notes/02_open_mysteries.md`.

## Layout

```
data/       transcriptions.md (all four ciphers, keys, sources), raw/ copies, ngrams.npz, z13_candidates.json
notes/      01 suspect matrix, 02 open mysteries, 03 Z13, 04 Z32, 05 solver tests, sources/ (URL notes)
tools/      ngrams, solver, ciphers, z13_names, z13_loose, pattern_windows, short_solve, length_curve,
            z408_control, radians
results/    JSON outputs and logs
```

Run with `uv run python tools/<script>.py`. Solvers use at most 4 worker processes. The n-gram model is built from the Gutenberg texts in the sibling `tamam-shud` project.
