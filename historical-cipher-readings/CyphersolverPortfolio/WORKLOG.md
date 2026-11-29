# Sources and reproduction

Prepared for review on November 29, 2026. The Mexican manuscripts in this packet come from the Federico González Garza papers at the Centro de Estudios de Historia de México. The Swedish manuscripts are from the Swedish National Archives, volume K 259. The American letter survives in four copies at Penn and in the Continental Congress office register. The case notes link the specific images used and the project contributions on which each reading depends.

The French personal advertisements were checked against the clippings in Didier Müller's *Correspondance personnelle chiffrée du Figaro*. The search form returned a blank decipherment for each of the eleven ads counted in this packet. Each case links the original clipping and full issue. The shared numeral rule accounts for five notices under three different headings. A sixth heading-2 comparison, from 1900, produced no coherent text with that method.

A follow-up OCR search covered 1,183 entries in the catalogue's unsolved set for 1875–1896 and 1900. It flagged 503 images with possible numeric text. Selected outputs and 108 earlier anonymous or numerically headed candidates missed by OCR were checked against the clippings. This produced no additional confirmed instance of the changing-heading rule. OCR missed or misread some numerals, so the five notices are a lower bound.

## Repeating the checks

Start in the directory named in each row. See the [public source restoration steps](../DATA.md) for the Düben and HathiTrust inputs. Run the commands in the directory indicated with Python 3.10 or later. The checks use the standard library and local transcriptions. To verify a transcription itself, compare it with the linked manuscript. On Windows, add `-X utf8` after `python` if the terminal uses a legacy encoding.

| Directory | Commands | What to inspect |
|---|---|---|
| CyphersolverPortfolio/complete-mexico | `python hernandez.py`, `python april19.py` | Read the April 1 and March 30 forms, compare the outgoing March 29 quotation with its source, and test the separate incomplete April 19 letter. |
| CyphersolverPortfolio/complete-press | `python verify.py` | Check 376 printed letters across five notices and test a proposed one-character repair on an additional ad. |
| CyphersolverPortfolio/complete-argonne | `python check.py` | Read both place names and reproduce the 26 ciphertext letters. |
| CyphersolverPortfolio/complete-numeric | `python verify.py` | Use the numeral before the first stop on each notice to decode every group. Re-encode 93 numerals and compare the five sources. |
| CyphersolverPortfolio/complete-catalogue | `python check_frankfurt_3700.py` | Compare the Frankfurt and Bellaso tables, including the order of all eleven rows. |
| MaderoTelegramConcordance1911 | `python verify.py`, `python check_gabriel.py`, `python check_name_controls.py`, `python check_coordinate_aliases.py` | Reapply the G.A. key to 21 coded spans. For April 27, compare direct pair readings, inferred row labels and the 14 possible omissions. Withhold each name in turn. Test the proposed ending with a unique-letter grid and list the pairs it would predict on another message. |
| CarbajalTelegram1914 | `python check_cipher_word_count.py`, `python check_order.py`, `python check_open_words.py`, `python check_memoir.py --amaya` | Count each coded group at its line of origin. Compare alphabetical bounds with the published phrasing. Check proposed vocabulary against unordered counts for all indexed memoir pages. |
| LovisaUlrikaCiphers/review-2026-11-29 | `python check.py`, `python check_march_lines.py`, `python check_march_values.py` | Run the inherited keys against transcribed groups. Compare the March and May plaintexts and the shuffled-key controls. Verify the full March line guide. Reproduce seven group readings and three supporting examples from other dispatches. For the date codes, compare the linked May and August manuscripts. |
| CyphersolverPortfolio/bonilla | `python replay.py` | Compare both May number strings with the June key and then with the three assignments for B and LL supplied by the surname. The contemporary newspaper separately checks the identification. |
| CyphersolverPortfolio/franklin | `python collate.py`, `python collate.py --alignment` | Compare 479 number groups on 49 manuscript lines. The alignment shows the dots and insertions, with uncertain readings marked. The signed sheet’s red glosses and the duplicate’s insertion can be checked in the linked facsimiles. |
| PresidioTelegrams1911 | Read `RESEARCH_STATUS.txt` beside the linked Hernández card. | Exchange each of the five stated letter pairs in both directions and copy other letters literally. The March 29 extension requires word division. The March 27 suggestion additionally requires four substitutions. |

## Evidence retained

The April 27 controls include conflicting and unsuccessful name alignments. The Carbajal study identifies two proposed words that the available evidence does not distinguish and records a failed dictionary-offset test. The Swedish study retains the May comparison as a control and distinguishes a historian’s dated citation from letters decoded in the dateline itself. The Franklin study identifies the specific Wharton omission it addresses. The identity of the extracts Friedman retained remains open.

The original pencil decryptions, the secretary’s account, the contemporary French decipherment and the earlier Cyphersolver contributions each have different evidential roles. The case notes identify which source suggested a reading and which source could independently test it.
