# Checks against the March, May and June letters

The contemporary March 6 clear and May draft give the training readings.
The June 15 clear is separate evidence where the same value recurs. The
undated early letter is identified by folios 96–97 because its date is
unresolved and because it was used to make the published reference key.
The undated letter at 90R–93L was outside training and has no clear copy
in the sources examined. Its readings are applications, with brackets
where the surrounding ciphertext remains uncertain.

| Code | March or May training | Independent test or target application |
| --- | --- | --- |
| 136 AVEC | 104R.02 *concourrir avec le Roi* and 105R.06 *plaisir avec lequel* | June 108R.10 *concerte avec le Roi* confirms. The sequence on 91L.16 mechanically yields *de concert avec*. |
| 143 B | 104R.03 *favorable* and 105L.02 *possible* | Target 90R.04 *sensible* and 91L.11 *visible* fit. Some other occurrences still require checking against their digits. |
| 144 B | 104R.04 *durable*, 104R.08 *veritables*, 105R.02 and 106L.01 *sensible*, *possible* | June 109L.11 ends *possible* with this homophone. |
| 190 COUR | 104R.02 *concourrir*, 105R.09 and 105R.16 *la Cour* | Early 097L.15 *courage* and the target at 91R.01 *notre Cour*. |
| 223 DES | May 105R.10 *pas avoir des idées* and 107R.02 *habilement des circonstances* | Target 90R.15 *des affaires* and 91L.08 *des doutes* follow directly; the latter changes *ses* to *des*. |
| 303 G | 105L.10 *longtems* and 106L.15 *longtemps* | The current target transcription has no certain instance. |
| 468 NOTRE | 104R.15 *de notre constitution* | June 108R.03 *sur notre correspondance* confirms. The sequence on 90R.17 gives *pour notre Cour*, 91R.01 *que notre Cour*. |
| 506 PE | 104R.09 *espéroit* and 106L.14 *persistera* | The current target transcription has no certain instance. |
| 511 PL | 105R.06 *plaisir*, 106L.01 *applique*, 107R.17 *s’explique*, and 105R.17 *planter* | Target 92R.01 mechanically yields *plaider ma cause*. It also fits *remplir ma tâche* at 90R.14, where other groups remain uncertain. |
| 630 TRO | 104R.08 *trouvé* and 105L.11 *trouvera* | Target 91L.17 yields IN-TRO-DU followed by an irregular ending. 92L.16 fits *de trouver* with several remaining segmentation issues. |
| 647 UNE | 104R.17 *d’une révolution* and 105R.03 *qu’une autre* | Target 92R.12 gives *d’une façon* with the adjacent known values. The group may take longer values in other passages. |
| 677 VOU | 105R.14 *de vouloir*, with native scan checked | Target 92R.01 *vous vou-li-es plaider ma cause*. |
| 678 VOUS | 105R.04–05 *Vous devés assés connoitre* | Target 90R.01 *de vous* and 92R.01 *vous voulies*. |
| 690 X | 104R.14 *aux inconveniens*, 105R.02 *vos deux*, 107R.17 *s’explique* | June 108R.02 *veux* confirms. |

The 91L.10 scan can also be corrected directly. The last digit
of `123` was initially taken as 8 in the smaller scan. Native IIIF
resolution shows a 3, and May 105R.16 independently confirms `123 175
257` as AN CI EN in *anciennes liaisons*. The sequence on 91L.10
`107 583 578 123 175 257 579 583 552 666 618 649 578 264` therefore
reads *à ses anciens serviteurs et* without filling an inferred letter.

The 91R.01 recovery is particularly informative:

```text
254  581 667 374 403 257 304 305 431  579 540 468   190  138  608 184 627   / 168 619  579
elle sa  vo  it  les en  ga  gé  ment s   que notre cour avoi t   con tra   / c   [té] s
```

The English is “she knew the commitments our court had entered into.”
The cipher for August independently confirms `627=TRA` in
*trahissent*. In March 104R.16 the same code borders *[au] travers*.
The value `619` is TI in
other parts of the cipher, so TÉ is an editorial reading in this
particular word.

The uppercase values above are local alignments. The bounded-anchor
comparison in `anchor_key.py` keeps a separate record of matches from
March/May and June/early. Some observations conflict because a
published reference fragment includes neighboring letters, because a
group is visually uncertain, or because the draft differs from what
was sent. The automatic output is kept as evidence rather than applied
wholesale. In particular `396` and `541` are inconsistent under
single fixed boundaries and need more research before a global change.
