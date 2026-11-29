# Debosnys manuscript scan audit

The underlying primary images are reproduced by the [Cipher Foundation](https://cipherfoundation.org/older-ciphers/debosnys-ciphers/) and preserved with the [Cyphersolver transcription](https://cyphersolver.com/debosnys.html). The two parts of the poem are `c4a.png` (lines 1–15) and `c4b.png` (16–20). `rhyme_grid.png` shows matching crops across the ten pairs of lines. `xd_grid.png` illustrates most of the dotted-X occurrences. These figures assemble crops from the source scans.

## Ending forms

- Lines 9 and 10 both end in a Venus-like glyph. Line 9's loop is open. Line 10's loop has a centered ink dot. The published transcription encodes both as `VENUS`.
- Lines 13 and 14 end with a small loop and a cross. The cross moves from the upper right to directly above the loop. The transcription already preserves this distinction.
- Lines 15 and 16 end in filled circles with an arrow and two short ticks below. The arrow has different orientation. Both lines end with the same preceding delta-shaped `DSMALL` glyph. Candidate ranking can test whether these endings share a longer suffix than the other pairs.
- The rhyming curl is recognizably similar across lines 1, 2, 17, and 18. There are small differences in the pen strokes, including fill and the direction of the curl. Identity at the cipher-key level remains a hypothesis.
- Treat the common 9-of-10 figure as a grouping of forms. A stricter transcription should retain the added dot in line 10 and the orientation in line 16 before testing whether either is meaningful.
- An exact random-pairing test conditioned on the set of twenty ending tokens gives 9/10 matches at p = 4.58×10⁻⁹ using the published transcription, and 7/10 at p = 6.87×10⁻⁸ when the dot and arrow direction distinguish glyphs. The exchangeable-ending null measures the strength of pairing alone. See `ending_test.py`.

## Dotted X and pictograms

- The neighboring dotted Xs in lines 3, 7, 11, 15 and 20 visibly have separate marks. In line 20 the bases almost touch. Across the examples the marks range from round dots to oblique ticks, with this variation appearing even within immediately adjacent pairs. I saw no stable dot-versus-tick rule.
- Deleting every dotted X erases the visual pairing at the ends of lines 3–4, where the preceding graphemes are an oval over an arrow and a tilde over an X.
- The published descriptive arrays place 3 of 7 potential pictograms at the beginning of a line in the poem, 6 of 33 in No. 9, and 2 of 5 in No. 10, against 20/278, 25/637 and 4/99 of all available glyph positions. Uniform-position hypergeometric tails are .0093, .0011 and .0119 respectively. This is exploratory and depends on the transcriber's pictogram labels. The visually oversized initial sun, leaf and anchor in the poem can be treated as optional elements in a candidate search. There are also interior examples.

## Historical notation

[Sektu's 2017 analysis](https://sektu.blogspot.com/search/label/Debosnys) independently considered reversed syllable boundaries (the nucleus and coda of one syllable followed by the onset of the next) and the dropping of onsets in some positions, based on nineteenth-century shorthand. He found that simple French syllable frequencies do not resemble the glyph distributions. He also notes that the Greek text on the reverse of the poem derives from Thomas Moore's Anacreon preface and leaves out the portion following Wisdom's question. Its possible relationship to the cipher is unproved.

The heading of the cryptogram contains `monographe . verse .`. Antoine-Joseph Rouyer used the term [Monographie universelle](https://catalogue.bnf.fr/ark:/12148/cb31262833r) in 1792 for a proposed writing system based on spoken language. The BnF catalogue says the proposed full work apparently never appeared. The historical usage establishes a possible sense of the word and there is currently no evidence that Debosnys used Rouyer's specific scheme.
