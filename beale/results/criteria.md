# Pre-registered search criteria

Written 2026-11-05, before any corpus text was scored against B1 or B3 (see `LOG.md`).
Only B2, the Declaration and synthetic data were used to develop the method.
Anything changed after the search starts is listed under "Amendments" with the reason.

## 1. What is searched

- **Ciphers.** B1 (520 numbers, max 2906), B3 (618 numbers, max 975), as printed in 1885 (`data/ciphers/`).
  B2 (763 numbers, misprints fixed) runs through the identical search as a **positive control**.
- **Key texts.** Every text in `data/corpus/manifest.csv` with status `ok`/`cached`: Project Gutenberg English
  texts whose every listed person died by 1885, a whitelist of anonymous texts (KJV Bible and its single books,
  Apocrypha, Magna Carta, Virginia charters, *Morals and Dogma*, almanacs...), Avalon Project documents from the 17th
  century to 1884 (charters, state constitutions, Virginia documents) and the 1885 pamphlet's own Declaration.
- **Hard length filter.** A text is tried for a cipher only if it has at least max(cipher) words (B1: 2906, B3: 975),
  and an offset is tried only if every cipher number falls inside the text.
- **Numbering variants** (`src/beale/text.py`). 8 tokenisations = hyphenated words one/two words x
  contractions one/two words x numerals counted/not counted. Dashes (`--`, em dash) always separate words.
  Identical word streams are scored once.
- **Letter.** First letter of the word (main) and last letter (secondary). Both are part of the primary search.
- **Offsets.** "Head scan": cipher number n -> word n + o for every o in [-50, +2000]. This contains the required
  offsets -50..+50, word-0 vs word-1 numbering (o = -1/0), and skipping a title, preface or contents of up to 2000
  words. "Chapter scan": for up to 200 headings per text (CHAPTER, BOOK, ACT, CANTO, LETTER, PSALM, ARTICLE...), first
  letter, base tokenisation, offsets heading +/- 50. For the Declaration (Gutenberg #1 and the pamphlet text) the word
  order is also reversed (numbering from the end).

## 2. Scoring metric

- English quadgram model (`src/beale/ngram.py`): counts from a fixed slice of the corpus (Gutenberg ids = 7 mod 20,
  first 300 such texts, 300k letters each), add-0.5 smoothing, log10.
- **Score S** of a decryption = mean log10 P(quadgram) over all quadgrams of four known letters
  (words without a Latin letter and out-of-range numbers are unknown).

## 3. Null and test statistic

- For each unit (text x cipher x tokenisation x letter mode x scan) the cipher and **K = 8 shuffled copies** (fixed
  seed 1885, the same shuffles for every text) are decrypted at every offset. A shuffle keeps exactly the same
  numbers, so the same letter multiset at each offset, and destroys only their order.
- z(o) = (S_real(o) - mean of the 8 shuffled scores at o) / (pooled shuffle s.d. x sqrt(1 + 1/K)).
- **Unit statistic T = max over offsets of z(o).** Each shuffle j gives a null draw T_j by the same formula against
  the other 7 shuffles (leave-one-out, s.d. factor sqrt(1 + 1/(K-1))).
- **Global threshold per cipher.** Pool all null draws T_j for that cipher across the whole search. Fit an
  exponential tail to the top 1% of them. **tau_c** = the value at which the expected number of null exceedances among
  the N_c real units equals 0.01 (family-wise error about 1%). For B2 the threshold is computed the same way.
- Reported for every unit: T, offset, the empirical tail probability of T among the pooled null draws, and a ranked
  table of the 50 best units per cipher.

## 4. What counts as a candidate key

A (text, variant, offset) is a **candidate** only if all hold:
1. T > tau_c for that cipher.
2. The decryption at that offset, read by eye, contains a run of real English words that forms a plausible fragment
   of the expected message (B1: a description of a location; B3: names and places), not just common quadgrams.
3. It is not explained by the text being a copy or variant of the Declaration that already "solves" B2 (that would
   be a key for B2, not B1/B3), and it is not an artefact of a single repeated word or letter.

Units with tau_c - 1 < T <= tau_c are reported as "near misses" and inspected, but are not candidates.

## 5. Validation that must pass (otherwise the search is not informative)

- **PC1, B2 control.** B2 must exceed tau_B2 for the Gutenberg Declaration (#1) and for the pamphlet Declaration, and
  those must be the top-ranked texts for B2. Any other text exceeding tau_B2 for B2 is a false positive and is
  reported.
- **PC2, injection test.** Synthetic ciphers built like B1 (520 numbers <= 2906) and like B3 (618 numbers <= 975) from
  random corpus key texts, encrypted with the reuse encoder calibrated to B2 (rho = 0.75), with Beale-like damage:
  a random start offset in [-50, 2000]; 2 numbering slips (all numbers above a random point shifted by a random
  1..10 words, like the 10 uncounted Declaration words); 1% of numbers replaced by a random misprint. B1-like
  plaintext: English prose; B3-like plaintext: a list of personal and place names taken from the corpus.
  The detection rate (T > tau_c for the true key) defines how much of the key space a negative result rules out.

## 6. Pre-declared limitations

- Keys outside the corpus (manuscripts, Beale's own text, a lost edition), non-word keys (letters, lines, pages),
  multi-step ciphers and numbering errors much larger than in PC2 are not covered.
- Translations whose translator is not listed in the catalogue may be later than 1885.
- A text whose numbering starts more than 2000 words in and not at a detected heading is only covered by the
  chapter scan, if at all.
- Gillogly-style alphabetical runs are analysed for the Declaration only, not across the corpus.

## Amendments

**A1 (2026-11-05, before the full corpus search).** Development after the first version of this file used only
the two Declaration texts (smoke test, which also printed B1/B3 statistics for the Declaration, all T < 4.1) and
synthetic injected ciphers. Two changes:
- *Tried and rejected:* letting the offset change at up to 30 blocks, or at up to 2 "slip" points, to absorb
  numbering slips. With the shuffled ciphers getting the same freedom, the null rose from a median of 3.5 to 6.4. At
  an extrapolated threshold for 10^6 units, power on slip-damaged synthetic keys *fell* from 42% to 19% (B1-like) and
  from 74% to 18% (B3-like). The rigid statistic in section 3 is kept unchanged.
- *PC2 now has two conditions:* "0 slips" (offset and 1% misprints only) and "2 slips" (as described in section 5),
  150 synthetic ciphers each for B1-like and B3-like, so power is reported for clean and damaged keys separately.

**A2 (2026-11-05 10:20, before any search result was inspected).** The first full run (K = 8) would have taken
about 17 hours. It was stopped after 127 texts; its outputs were deleted unread and the search restarted with
**K = 4 shuffles per unit** instead of 8. The z normalisation already includes the sqrt(1 + 1/K) factor, so z stays
calibrated; the pooled null still has 4 draws per unit. The scoring code was also made faster (one table lookup
instead of two); on a test text it gives the same T and offsets as the original code to 1e-3. Everything else
in sections 1-5 is unchanged.

**A3 (2026-11-05, after the primary search had been analysed; secondary and exploratory).** The primary
search found nothing for B1 or B3. Its top units were decryptions with 24-74% unknown letters, and the injection
test showed low power on keys with numbering slips (B1-like 19%, B3-like 56%). This amendment adds a
**secondary run** that is not part of the pre-registered test and cannot change the primary verdict:
- Identical to sections 1-3 except that an offset is scored only if **at least 90% of the decrypted letters are
  known** (the cipher number lands inside the text on a word with a Latin letter). The real and shuffled rows share
  the same numbers, so the filter removes the same offsets from both. tau is refitted from this run's own null.
- The 90% cut was chosen after seeing that the primary top units were letter-poor, so the run is labelled as
  exploratory. It is fixed now, before the secondary run starts, and will not be tuned on its results.
- Power is measured on the identical 600 synthetic ciphers (same seed) under the same filter.
- Outputs: `results/search_known90/`, `results/summary_known90.json`, `results/injection_known90.json`. The
  primary outputs are untouched. Any unit above the secondary tau goes through the same inspection rules (section 4)
  and would be reported as a lead for follow-up, not as a pre-registered finding.
