# Transcriptions, keys and reproduction

These reports concern Swedish National Archives volume **SE/RA/710003/02/008/b/K 259**, digital series **A0073297**. The archive numbers facing-page scans. L indicates the left side and R the right side of a scan. [Riksarkivet volume](https://sok.riksarkivet.se/arkiv/2irhTz3D4YH9EMiS4a9pL2) · [IIIF manifest](https://lbiiif.riksarkivet.se/arkis!A0073297/manifest)

Ashton Allen’s earlier public study contains the March and January identifications and the readings of 710 and 732. The working paths named in `swedish-notes.txt` refer to that study. The present packet compares the identifications with Cyphersolver’s November 27 reading and corrects the interpretation of 740 in the August letter. [Earlier study and supporting files](https://github.com/ashtonwallen/ciphers/tree/f8fca044425f5ed42c662491f5646ac5ae35844e/lovisa-ulrika/lovisa-ulrika)

The [source restoration command](../../DATA.md) retrieves the following unchanged copies of work by Brice Dudout and Cyphersolver contributors. The links pin the project revision used in the numerical check. The project credits Daniel Bourdeau, Brice Dudout, George Lasry and contributors and releases its text under CC BY 4.0. [Project and license](https://cyphersolver.com/) · [License terms](https://creativecommons.org/licenses/by/4.0/)

| Local file | Project source |
|---|---|
| `key-c01.json` | [First French key](https://github.com/dbourdeau/cyphersolver/blob/5d4b30b8e21c0be666a82bebcb79402e684ab209/targets/duben1764/dudout/system_a/key_c01.json) |
| `key-c02.json` | [Expanded French key](https://github.com/dbourdeau/cyphersolver/blob/5d4b30b8e21c0be666a82bebcb79402e684ab209/targets/duben1764/sysA_1616/keyc02/key_c02.json) |
| `march-clear.txt` | [Transcription of the March decipherment](https://github.com/dbourdeau/cyphersolver/blob/5d4b30b8e21c0be666a82bebcb79402e684ab209/targets/duben1764/tx/p1764-03-06.txt) |
| `cipher-104.txt` | [Two-pass ciphertext transcription](https://github.com/dbourdeau/cyphersolver/blob/5d4b30b8e21c0be666a82bebcb79402e684ab209/targets/duben1764/sysA_1616/letter104/c104R-105L_merged.txt) |
| `nov27-reading.txt` | [November 27 proposed reading](https://github.com/dbourdeau/cyphersolver/blob/5d4b30b8e21c0be666a82bebcb79402e684ab209/targets/duben1764/sysA_1616/letter104/reading_104R-105L_key_c02_tagged_clears2711.txt) |

The separate group comparison uses brief August, May and June extracts in `independent-windows.txt`. Its report links the individual source transcriptions and the earlier conjecture table. Run `python -B check_march_values.py` to reproduce the seven March windows and their external checks. [Numeric readings, caveats and sources](March-numeric-values.md)

Ashton Allen (ashtonwallen) and Codex prepared the local research transcriptions of the Finland report, the Swedish cipher windows, the cipher tail and the May draft. Their image links and individual qualifications are in the two reports and `swedish-notes.txt`. The published scholarship is Olof Jägerskiöld, *Hovet och författningsfrågan 1760–1766* (1943), p. 149, note 4. [Printed page](https://archive.org/details/IA41548004_0011/page/n178/mode/1up)

Run `python check.py` from this directory with Python 3.10 or later. It reads local files and prints the results. The received cipher transcription has 31 main lines. The test excludes a separate interlinear row and groups explicitly struck through, retains question marks as uncertainty, and keeps the other 592 entries. The comparison removes case, accents and punctuation and sums the lengths of ordered exact blocks of five or more normalized letters. The output uses # as an unknown group. Scores measure matches to a given witness and supplement the manuscript evidence.
