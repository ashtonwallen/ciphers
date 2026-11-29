# Pre-registered criteria

Written 2026-11-04, **before** any corpus was downloaded or searched. Nothing in this file is edited after
results come in. Any deviation goes in `results/LOG.md` and the report, marked as a deviation.

## Objects being tested

- **Main code**: lines L1, L3, L4, L5 (44 letters). **Full code**: plus struck line L2 (50 letters).
- Every metric is computed as the **best value over the reading lattice** (`data/lattice.json`), and it is
  also reported for the **primary-only reading** (tier A letters only). A hit that needs a tier B or C letter is
  flagged with the slots it depends on.

## Text representation

Each source text becomes a sequence of word-initial letters A–Z. A "word" is a maximal run of letters,
allowing internal apostrophes and hyphens. Tokens with no letters (for example numerals) are dropped.
Verse-line starts are recorded where the source has line structure.

## Search metrics (computed per text)

1. **H-contig** (exact sequence): the code lines are concatenated, the text's initial-letter string is slid across
   them, and the score is the maximum number of matching positions over all windows. Equivalent to
   44 (or 50) minus the minimum Hamming distance. The longest exact run within the best window is also recorded.
2. **H-lines** (line-level, independent passages): for each code line, take the maximum number of matching positions over all
   windows of that line's length. Score = sum over lines. Each line may come from a different passage.
3. **G-lines** (small gaps): per-line DP alignment. Each code letter consumes one word, scoring +1 for a match
   and 0 for a mismatch. Between consecutive code letters the text may skip 0, 1 or 2 words at −0.5 per skipped word.
   Score = sum over lines of the per-line maximum.
4. **A-lines** (anchored): as H-lines, but each code line must start at a verse-line start in the text.
   Only computed for texts with line structure.

## Null model

- **Null strings**: random strings with the same line lengths, drawn i.i.d. from the 1930s–40s
  word-initial letter distribution (baseline corpus). Each null string gets a **matched null lattice**:
  alternatives are added at the same slot positions and in the same number as the real lattice, drawn from
  the same distribution (distinct from the slot's primary). The X-variant and struck-S deletion structure
  is mirrored too. Null strings therefore get exactly as many chances of a lucky match as the real code.
- **N_null = 200** null lattices run through the identical search (fixed seed 1948). The number may be raised
  if run time allows, but never lowered after seeing results.
- **Per-text statistic**: z = (real − mean_null) / sd_null, plus the empirical p-value
  p = (1 + #{null ≥ real}) / (N_null + 1).
- **Family-wise statistic**: for each metric, Z_max = maximum over all texts of the per-text z. The null distribution of
  Z_max comes from computing, for each null lattice, its own maximum z over all texts (each null's z
  is computed against the other nulls, leave-one-out). The family-wise p is the share of null Z_max ≥ real Z_max.

## Decision thresholds (fixed in advance)

| Label | Condition |
|-------|-----------|
| **Noise** | family-wise p ≥ 0.05 for the metric, or per-text p > 0.01 |
| **Weak / suggestive** | family-wise p < 0.05 **and** per-text p ≤ 0.01 |
| **Interesting** | family-wise p < 0.01, survives the primary-only reading, and does not depend on a single tier B/C letter |
| **Candidate source** | an actual plaintext: a match covering ≥ 90 % of the letters of at least one full code line of length ≥ 9 (≥ 9/9, 10/11, 12/13), or ≥ 75 % of the 44-letter main code under H-contig. This is judged on absolute fit, not just significance, because a genuine source of an initialism should match almost exactly. |

Three or more metrics on the same text count as one family per metric. No result is promoted on the
strength of a single metric when the others are null. That is reported, not hidden.

Even "interesting" requires the per-text hit to be checked by eye. If the matched passage is
semantically meaningless (a run of common function-word initials such as T, A, I, S), the report says so.

## Baseline (letter-frequency) tests

- Models: (U) uniform over 26 letters; (L) ordinary English letter frequencies; (I) English word-initial
  letter frequencies; (I2) initial-letter bigram Markov model within lines. All are estimated from the same 1930s–40s baseline corpus,
  with add-0.5 smoothing.
- Report log-likelihoods of the main and full code, and the log10 likelihood ratios I:L, I:U, I2:I.
- Null for this test: 10,000 strings of the same length drawn from L and 10,000 drawn from I. Report
  where the code's log LR (I vs L) falls in each distribution (percentile). The known result "fits initials
  better" is **reproduced** if log10 LR(I:L) > 0 **and** the code's LR sits inside the central 95 % of the
  initials-generated distribution while lying above the 95th percentile of the letters-generated one.

## Cipher hypotheses

- Monoalphabetic substitution and columnar transposition (2–11 columns) are scored by hill-climbing with
  English letter quadgram log-probabilities from the baseline corpus. Fixed restarts: 30 for
  substitution, all column counts with 20 restarts each for transposition.
- The real code's best score is compared with the same procedure run on 100 null strings (initial-letter
  model) **and** on a positive control: 100 random 44-letter English plaintext snippets put through a random
  substitution or transposition.
- **Reading**: the cipher hypothesis gains support only if the real code's best score is above the 95th
  percentile of the null and inside the positive-control distribution. Otherwise "not distinguishable from noise".
  With 44 letters a "solved" plaintext is only accepted if it is readable English. No such reading is expected.

## Other hypotheses

- Horse-racing / betting notation, nautical and telegraphic conventions, and engineering mnemonics: no
  comprehensive public-domain corpus exists. They are assessed structurally (the letters and symbols each
  convention needs, versus what the code contains) and with exact or near-exact matching against hand-built lists
  of documented phrases. Those lists are short, so a non-match there is weak evidence and is reported as such.
