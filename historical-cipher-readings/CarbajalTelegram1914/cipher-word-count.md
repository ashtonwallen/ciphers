# Coded-word count for CMXV.35.3464.1

The August 2, 1914 telegram has **40 coded group occurrences, representing 35 distinct groups**. The published quotation supports readings for **17 of 40 occurrences (42.5%)**, covering 13 distinct groups. Two further codewords can be individually placed in the quoted succession clause if the inferred alphabetical order holds. Including those two raises coverage of the quoted passages to **19 of 40 (47.5%)**, or 15 of the 35 distinct groups. The count measures coverage of the partial reading. The codebook and the function of *cerodos* remain unknown. [Original telegram](https://visor.cehm.org.mx/assets/docx/fondos/jzd/CMXV/35/3464/1/CMXV.35.3464.1.0001.jpg) · [Published quotation, p. 362](https://insurgente.org/wp-content/uploads/2025/04/taibo-paco-ignacio-pancho-villa-una-biografia-narrativa.pdf#page=362)

| Evidence for each reading | Occurrences | Distinct groups |
|---|---:|---:|
| Original alignments to the published quotation, including repeated title and names | 17 | 13 |
| Additional placements within that quotation under the alphabetical model, *socavon* and *livido* | 2 | 2 |
| Prior readings supported by page-level vocabulary and the telegram's grammar | 13 | 12 |
| Further candidates supported by page vocabulary, grammatical position and alphabetical neighbors, *dulixio cerodos* and *aojar* | 2 | 2 |
| Tentative place, title and surname in the forwarding instructions | 3 | 3 |
| Verb sense proposed for *colmillada*, with its exact form unresolved | 1 | 1 |
| Open slots after *elecciones* and *aprobación*, *posesional* and *escandalara* | 2 | 2 |
| **Total** | **40** | **35** |

The rows are mutually exclusive. The two open slots have several proposed readings. The three routing guesses and the verb with unresolved inflection also lack an established exact reading. The 15 page-supported occurrences are proposals drawn partly from unordered page counts. [Word-by-word ledger](data/cipher-word-audit.tsv) · [Tests of the open words](open-word-tests.md)

**Counting convention.** Count each visible codeword head as one occurrence. Each of the six *cerodos* tokens attaches to the preceding head, including the two groups split by a line break. This gives 46 typed cipher tokens before grouping. *Ganar* occurs three times. *Venera*, *turin cerodos* and *maella* each occur twice. *Ganars* counts separately as a distinct spelling with a proposed plural reading. The address, date, clear Spanish and the cancellation on line 6 contribute zero coded groups.

Run `python -B check_cipher_word_count.py` to check every word in the 14 body lines against the transcription. The successive counts of group starts are **1, 2, 0, 0, 5, 3, 3, 2, 4, 5, 2, 1, 7, 5**. Each ledger entry records all its starting line numbers, including both instances of *ganar* on line 13. [Transcription](transcription.txt) · [Audit script](check_cipher_word_count.py)
