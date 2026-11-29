# Tamam Shud code: testing the initialism hypothesis against a public-domain corpus

*Run of 2026-11-04/05. Reproduce with `uv run python run_all.py` (see README). Criteria were pre-registered in
`results/criteria.md` before any search. Full tables: `results/top_hits.md`. Raw outputs: `results/*.json`.*

## Verdict

1. **The code looks like English word initials.** This reproduces the known result.
   Under a 1930–31 English word-initial model, the 44-letter main code is about **10^5.6 ≈ 360,000×** more likely
   than under ordinary English letter frequencies, and about **10^7.2 ≈ 18 million×** more likely than under uniform
   random letters. Its likelihood ratio sits in the middle of strings that really are generated from initials
   (77th percentile). It sits above every one of 10,000 strings generated from ordinary letter frequencies. This holds for the
   M/W variants, for the struck line, and for initial-letter models built from the KJV, poetry or Shakespeare instead of 1930s prose.
2. **No text in the searched corpus is the source.** The corpus is 70 texts and 5.3 million words: every FitzGerald Rubaiyat edition
   available, other Rubaiyat and Persian translations, the KJV, prayer books, hymnals, the major verse anthologies,
   Australian bush verse, Kipling, sea songs, Shakespeare, Bartlett's quotations and electrical/telegraph handbooks.
   **All eight pre-registered metrics are noise** (family-wise p = 0.61–0.88). The best absolute fit to any whole line is
   9/13 letters. A real source of an initialism would match close to 13/13.
3. **The only nominally significant result is a chance match.** It is an exploratory line-level hit, line 5 against FitzGerald's
   Rubaiyat (family-wise p ≈ 0.016 before correcting for the 15 exploratory metrics). It matches 9 of 13 letters in FitzGerald's *prose
   introduction* ("…Vizier to Alp Arslan the Son, and Malik Shah the Grandson, of Toghrul…"). It only reaches that
   score if the first letter is read as **V** (a disputed reading), and on the primary reading it falls to p ≈ 0.08.
   Under the pre-registered rules it is not "interesting".
4. **The code is not distinguishable from noise as a simple cipher.** Substitution: the hill-climber's best score on the
   code is at the 40th percentile of random initial-letter strings. Caveat: at 44 letters the method is weak; it recovers
   only 31% of characters on the positive control. Columnar transposition **is effectively ruled out**: the code scores
   like noise, far below every enciphered-English control. The code also has 1 E, where 44 English letters
   would have about 5.6 (P(≤1 E) ≈ 0.018).
5. **None of the 16 documented mnemonics and conventions tested shows up in the code.** No mnemonic overlaps any line by more than 2 consecutive letters,
   which is what chance gives. Betting, telegraph-code and nautical notations do not fit the code's structure (no digits, no fixed
   letter grouping, Q not followed by a valid Q-code letter). The mnemonic lists are short, so this is weak evidence.

**What this rules out:** the code being an initialism of any contiguous passage, or of line-by-line passages
(exact or with small skips), from the texts listed in Appendix A, under any reading in the lattice. That includes
the FitzGerald Rubaiyat text the code was found in, as far as it survives in Gutenberg's 1st/5th-edition texts. **What it does not
rule out:** a source outside the corpus (a letter, a private phrase, a newspaper, a 1940s popular song or
a prayer not in these hymnals); an initialism with heavy omissions; or a personal shorthand. Those are untestable without
the source. This matches the earlier conclusions of the Adelaide group and of Rehling (2014, via Wikipedia).

---

## 1. Transcription and lattice

Five sources were compared (`data/transcriptions.md`): Wikipedia, three University of Adelaide project reports
(2009, 2012, 2016) and N. Pelling's *Cipher Mysteries*. They agree on the base text:

```
L1  WRGOABABD
L2  MLIAOI           (struck through; resembles L4)
L3  WTBIMPANETP
L4  MLIABOAIAQC      (an X written above the O)
L5  ITTMTSAMSTGAB
```

Disputed characters were represented as a lattice (`data/lattice.json`) with three tiers: A = primary reading,
B = alternative raised in published analyses, C = raised informally.

| Slot | Alternatives | Tier |
|---|---|---|
| L1 first letter | W / M | B |
| L1 3rd | G / C | C |
| L2 first, last | M / W; I / L | B |
| L3 first | W / M / N | B, C |
| L3 6th | P / D / B | C |
| L4 X above O | ignore; X replaces O; X before/after O | B |
| L4 last | C / E | C |
| L5 first | I / V | B |
| L5 11th | G / C | B |
| L5 struck S (9th) | keep / delete | B |

The struck line is analysed separately (the "full" variants). It is never merged into L4. Line breaks are treated as possible
passage boundaries. Every search metric takes the **best score over the whole lattice**. The null strings get
a lattice of exactly the same shape (same number of alternatives at the same slots, same X/deletion
structure), so the real code is not favoured by having more readings. Each metric is also reported for the primary reading alone.

Not verified independently: the photograph itself. All readings come from published transcriptions.

## 2. Baselines (step 4)

Models built from 20 issues of *Astounding Stories* (Jan 1930 – Aug 1931; 1.57 M words). These are public domain in the US
through non-renewal. Add-0.5 smoothing.

| Reading | log10 L uniform | letters | initials | initial bigram | log10 LR initials:letters |
|---|---|---|---|---|---|
| Main, W/W (44) | −62.26 | −60.57 | −55.01 | −54.32 | **+5.55** |
| Main, M/M variant | −62.26 | −60.54 | −55.50 | −54.91 | +5.04 |
| Full incl. struck line (50) | −70.75 | −68.12 | −62.54 | −62.08 | +5.58 |

- Null check: among 10,000 strings drawn from **letter** frequencies, none reaches the code's LR (95th pct −1.47).
  Among 10,000 strings drawn from **initial** frequencies, the code sits at the 77th percentile (central 95% band +0.80 to +7.50).
  The pre-registered "reproduced" condition is **met**.
- Robustness to era and register: initial-letter models from the KJV (−56.1), poetry anthologies (−54.9) and
  Shakespeare (−54.8) all fit far better than letter frequencies (−60.6). The result does not depend on the 1930s corpus.
- Word order (exploratory): adding an initial-letter bigram model raises the likelihood by 10^0.69. That is the 96th percentile for
  i.i.d. initial strings and the 59th for bigram-generated strings. This is mild evidence that consecutive letters follow English word-order patterns,
  consistent with real phrases rather than random initials. It was not pre-registered, so treat it as a lead.
- Notable deviations: A (8 vs 4.7 expected), B (5 vs 2.0), M (4 vs 1.8) and Q (1 vs 0.1) are over-represented.
  H (0 vs 3.1), F (0 vs 1.8) and W (only as the disputed L1/L3 first letter) are under-represented.

![Letter frequencies](fig_letter_freq.png)
![LR null](fig_lr_null.png)

## 3. Corpus search (steps 5–7)

**Metrics** (pre-registered): H_contig, the whole code as one ungapped run; H_lines, each line matched to its own best passage;
G_lines, each line allowing 0–2 skipped words between letters at −0.5 each; A_lines, each line forced to start at a verse-line start.
Each was run on the main code (44) and the full code (50). Per-line versions are reported as **exploratory**.

**Null:** 500 matched null lattices drawn from the initial-letter model. The pre-registration said 200 "or more". It was raised before any
result was seen. Per-text z and empirical p come from these nulls. The family-wise p compares the code's maximum z over all 70 texts with each null's own leave-one-out max z.

| Metric | Best text | max z | family-wise p | Label |
|---|---|---|---|---|
| H_contig_main | Songs of Hafiz | 1.53 | 0.745 | noise |
| H_contig_full | Paterson, Old Bush Songs | 1.07 | 0.878 | noise |
| H_lines_main | FitzGerald Rubaiyat (1st/5th) | 1.67 | 0.605 | noise |
| H_lines_full | Persian Mystics: Rumi | 1.39 | 0.715 | noise |
| G_lines_main | FitzGerald Rubaiyat (1st/5th) | 1.09 | 0.816 | noise |
| G_lines_full | Persian Mystics: Rumi | 1.12 | 0.782 | noise |
| A_lines_main | Bustan of Sadi | 1.44 | 0.729 | noise |
| A_lines_full | Palgrave, Golden Treasury | 1.18 | 0.858 | noise |
| *H_L5 (exploratory)* | *FitzGerald Rubaiyat (1st/5th)* | *4.45* | *0.016* | *weak, see below* |
| *G_L5 (exploratory)* | *FitzGerald Rubaiyat (1st/5th)* | *4.45* | *0.014* | *weak, see below* |

The other 13 exploratory per-line metrics all have family-wise p ≥ 0.24.

**Absolute fit** (pre-registered "candidate source" thresholds of 90% of a line, or 75% of the code): nothing
comes close. The best matches are L1 6/9, L3 8/11, L4 7/11, L5 9/13, and the whole code 15/44. These best-of-corpus matches are the kind of
coincidence the null produces routinely. The null's own maxima per text reach the same 25–28 out of 44 for H_lines.

**The line-5 Rubaiyat hit, examined.** The passage is from FitzGerald's biographical introduction, reprinted in
two Gutenberg texts (#246 and Heron-Allen's #38511), not from the quatrains:

```
code   I/V T  T  M  T  S  A  M  S  T  G  A  B
text   V   T  A  A  T  S  A  M  S  T  G  O  T
       Vizier to Alp Arslan the Son, and Malik Shah the Grandson, of Toghrul
```

It matches 9/13, including a run of 6 ("…the Son, and Malik Shah the Grandson"). Reasons it is not a finding:
(a) it needs the tier-B **V** reading, and the primary reading gives 8/13 with family-wise p ≈ 0.08; (b) it is one of 15 exploratory line metrics,
so after Bonferroni p ≈ 0.2; (c) it is far below the 12/13 a genuine source would give; (d) the 4 mismatches include the
line's last two letters, and the matched words are a genealogy of Seljuk rulers with no plausible link to the case.
It is a good example of how a forking-path search turns up "Rubaiyat connections".

**Pattern across categories:** Rubaiyat/Persian texts sit slightly above zero, and Bible/prayer/hymn texts sit slightly below
(figure). Both effects are well inside the null band. The null strings come from 1930s prose initials, so texts whose initial
distribution is closer to that (and to the code's A/B/M excess) score a little higher. That is a frequency effect, not a source signal.

![Per-text z](fig_search_z.png)

## 4. Cipher hypotheses (step 8)

Hill-climbing with English quadgram log-probabilities (from the baseline corpus) on the 44-letter main code, 100
null strings and 100 positive controls (44-letter English passages from Lawson/Paterson, randomly enciphered).

| Hypothesis | Code score | Null mean / 95th pct | Code percentile in null | Positive control | Reading |
|---|---|---|---|---|---|
| Monoalphabetic substitution | −186.9 | −185.9 / −176.2 | 40th | mean −177.7; code at 12th pct; 31% characters recovered | Not distinguishable from noise. **Low power** at 44 letters |
| Columnar transposition (2–11 cols) | −238.5 | −234.8 / −212.9 | 39th | mean −180.1; code below all 100 | **Ruled out** (scores like noise; also only 1 E) |

Best "decryptions" are gibberish (substitution: `ULDBREREFUNEASTRYINTSPAREBRARCHANNSNORSONDRE`), as are the nulls'.
The substitution result is weak because 44 letters is near the unicity limit and the hill-climber often fails
even on true ciphertext. A failure to find a substitution solution is not strong evidence against one. The strong
fit to initial-letter frequencies (section 2) is better evidence: a substitution cipher of ordinary English would only
look like initials by coincidence. Vigenère-type and one-time-pad hypotheses were not tested (the Adelaide groups covered these).

![Cipher](fig_cipher.png)

## 5. Non-text hypotheses (step 8)

- **Mnemonics:** resistor colour code, ROYGBIV, planets, staff lines/spaces, orders of sharps/flats, cranial nerves,
  taxonomic ranks, HOMES, ELI the ICE man, Red Right Returning, the 1924–42 RAF phonetic alphabet, compass points and
  sol-fa. Each was tested as a letter sequence against every line and the concatenation, over the lattice. The longest run of agreement is ≤ 2
  for every one, all with p ≥ 0.18 against random lines (`results/other.json`). Nothing matched.
- **Horse-racing bets:** contemporary bet and form notation uses numerals and fractions (odds, stakes, race numbers),
  and the code has none. An all-letter scheme such as horse-name initials can't be tested without 1948 race cards, which are not open data.
  **Untested, not ruled out.**
- **Telegraphic codes:** commercial code books use fixed 5-letter groups and Q-codes are 3-letter groups from QA–QU. The code has
  neither (its only Q is followed by C). **Doesn't fit.**
- **Nautical signals/log shorthand:** 1–4-letter flag hoists or mixed letters and numbers. **Doesn't fit.**

## 6. Limitations and assumptions

- Corpus limits: only US public-domain Gutenberg texts. Missing: the 1662 Book of Common Prayer proper (a Scottish
  BCP/liturgy and a 1917 soldiers' prayer book stand in), *Hymns Ancient & Modern*, Sankey, 1930s–40s popular
  songs, newspapers, and FitzGerald's 2nd–4th editions as separate texts. The Whitcombe & Tombs edition the code was found in is
  not separately available. Its quatrains are FitzGerald's 1st edition, which is covered by #246.
- The baseline corpus is pulp science fiction from 1930–31, not Australian English of 1948. The robustness check with
  the KJV, poetry and Shakespeare models suggests this hardly matters for initials.
- Initialism variants not tested: skipping function words (e.g. dropping "the", "a"), first letters of
  sentences or verse lines only, or a source with deliberate letter substitutions. G_lines allows short skips but not
  systematic omission.
- Gutenberg texts include editorial apparatus (introductions, notes, indexes), which adds coincidental matches. This
  affects real code and null alike, so significance is not biased.
- z-scores for short texts have discrete, low-variance null distributions, so per-text p-values (minimum 1/501) are
  the more reliable figure.
- Deviations from the pre-registration: N_null raised 200 → 500 (allowed). The transposition "no E" statistic was
  corrected to P(≤1 E), because the code does contain one E (in L3). The navy-hymn file (a 45-word stub) was
  dropped before searching.

## Appendix A: Texts searched

See `data/sources.json` (Project Gutenberg numbers). Word counts are in `results/search_results.json`.
Rubaiyat (6 texts: FitzGerald 1st & 5th eds, FitzGerald with *Salaman and Absal*, Dulac FitzGerald, Heron-Allen's
*Sufistic Quatrains* with Whinfield, *Persian Literature* vols 1–2); Persian poetry (7: Jami, Rumi ×3, Sadi, Hafiz ×2);
KJV Bible; prayer books & hymnals (10); poetry & song (21: Golden Treasury, Oxford Book of English Verse, Home Book
of Verse ×4, American Songs and Lyrics, Lyra Heroica, Paterson ×3, Lawson ×2, Kipling ×4, Shanty Book, Naval Songs
and Ballads, Songs of the Sea, Shakespeare); Bartlett's *Familiar Quotations*; technical (3: telephony/telegraphy ×2,
radio amateur handbook).

## Sources

- Wikipedia, "Tamam Shud case": https://en.wikipedia.org/wiki/Tamam_Shud_case
- Univ. of Adelaide, Final report 2009: https://www1.eleceng.adelaide.edu.au/personal/dabbott/wiki/index.php/Final_report_2009:_Who_killed_the_Somerton_man%3F
- Univ. of Adelaide, Final Report 2012: https://www.eleceng.adelaide.edu.au/personal/dabbott/wiki/index.php/Final_Report_2012
- Univ. of Adelaide, Final Report/Thesis 2016: https://www.eleceng.adelaide.edu.au/personal/dabbott/wiki/index.php/Final_Report/Thesis_2016
- N. Pelling, Cipher Mysteries: https://ciphermysteries.com/?p=1893
- Project Gutenberg: https://www.gutenberg.org/
