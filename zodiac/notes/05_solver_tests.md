# Solver tests: is Z13 or Z32 solvable by statistics alone?

## Solver

`tools/solver.py`. Homophonic substitution solver: each glyph gets a letter, and several glyphs may share one. The score is a quadgram log-likelihood from a 28.2-million-letter Gutenberg corpus (`tools/ngrams.py`), minus the likelihood cost of homophones: each letter picks one of its glyphs uniformly, so the score subtracts sum(count x log10 #glyphs). Without that term, solvers collapse into strings like THETHERETHE. Search is heat-bath annealing: visit each glyph, score all 26 letters, and sample one. The temperature runs from 15 down to 0.3.

## Positive controls: does it work when a solution is recoverable?

- **Real Z408** (408 glyphs, 54 distinct), from a random start, four independent runs of 4,000 sweeps each (`tools/z408_control.py`, `../results/z408_control.json`): the best-scoring run recovered **96%** of letters ("ILIKEKILLINGPEOPLEBECAUSEITISSOMUCHFUN..."). The other runs got stuck at 36-64%, but the right answer is the one with the highest score. So the solver is sound.
- **Length curve** (`tools/length_curve.py`, `../results/length_curve.json`). Windows of Zodiac's own solved plaintext (Z408 + Z340, not in the training corpus) are enciphered with a fresh Z408-like key (54 glyphs, homophones roughly in proportion to letter frequency). 8 trials per length, 4 restarts x 1,000 sweeps:

| Length | Distinct glyphs (mean) | Letters recovered (mean) | Trials >= 80% recovered | Solver's answer outscores the truth |
|---|---|---|---|---|
| 13 | 11.1 | 9% | 0 / 8 | 8 / 8 |
| 32 | 24.0 | 7% | 0 / 8 | 8 / 8 |
| 69 | 36.8 | 9% | 0 / 8 | 8 / 8 |
| 100 | 42.8 | 13% | 0 / 8 | 8 / 8 |
| 150 | 47.0 | 21% | 0 / 8 | 8 / 8 |
| 200 | 49.1 | 24% | 0 / 8 | 8 / 8 |
| 340 | 50.4 | **84%** | **6 / 8** | 6 / 8 (near-truth variants, as with Z408's own ITIAMORE) |

The last column is the important one. At 200 letters and under, the solver's wrong answer scores higher than the true plaintext every time. So the scoring function itself prefers garbage to the truth. A better search can't fix that, because it would just find better garbage. Only outside information (a key, a crib, a known name) can break the tie. This fits von zur Gathen's unicity estimate of 80-152 characters for Z340's system, given that a practical n-gram score needs more text than the theoretical minimum.

## Z13 and Z32 against null ciphers

`tools/short_solve.py`, `../results/short_solve.json`. The real cipher is solved 8 times with different seeds. The null set is 40 random glyph sequences with the same length and the same repeat-group sizes, with the repeats placed at random.

| | Real best score | Null range (min / median / max) | Real's percentile among nulls | Distinct answers from 8 seeds |
|---|---|---|---|---|
| Z13 | -32.6 | -36.1 / -33.6 / -30.3 | 78th | 1: OFTHEREMENTOM |
| Z32 | -102.7 | -105.6 / -103.4 / -101.2 | 63rd | 8, e.g. SOFTHEREANDTHEMANDOFTHERESHALLYO |

Both real ciphers sit inside the null range. The solver's output for them (strings of OF THE / AND THE / THERE) is what it produces for any pattern of that shape. That is noise, with no sign of a hidden message. For Z32, every seed gives a different answer.

## What is promising vs. noise

| Result | Verdict |
|---|---|
| Z13's literal repeat pattern rejects all but ~1 in 4 million random census name pairs | **Real constraint**: usable as a filter on any proposed name |
| No suspect's name fits Z13 literally | **Real**, small negative evidence against "the name is in Z13" claims |
| Z408 and Z340 keys don't fit Z13 or Z32 (0 corpus passages) | **Real**: both short ciphers use other keys or another system |
| Z32 has 29 distinct glyphs, so it can't be simple substitution | **Real** |
| Solver output for Z13/Z32 | **Noise** (inside null range; truth loses to garbage at these lengths) |
| Name "solutions" needing anagram, typo or extra steps | **Noise**: 1 in 8 random names pass the anagram reading |
| Radian angles at Mt. Diablo | **Noise**: 60.5 deg, and random sites do as well 31% of the time |
| Stampher's Z32 phrase fits the repeats | Necessary, not sufficient: 1 in 3,500 sentences fit |

## Limits

- The corpus is 1900-1940s prose and verse, not 1960s American letters. Short texts are dominated by function words either way.
- The Z408-like key with random homophone choice is a generic model. Zodiac cycled homophones in Z408, which makes the cipher easier to attack, so the curve is slightly pessimistic.
- Only substitution was tested on Z13/Z32. Transposition, nulls or a map-based scheme would add more freedom, which makes the conclusion (not solvable alone) stronger.
