# Six open words in the August 2 telegram

**The strongest new allocation is *socavon* → *su* and *livido* → *lugar*.** The known wording of the succession clause and alphabetical order yield one choice for each codeword. Two other readings gain support from grammar. *Dulixio cerodos* can supply the article *el* before *mando*, and *aojar* can supply the noun *aprobación* after *la*. The adjective following *aprobación* and the word following *elecciones* remain open. [CEHM telegram](https://visor.cehm.org.mx/assets/docx/fondos/jzd/CMXV/35/3464/1/CMXV.35.3464.1.0001.jpg) · [Published comparison, p. 362](https://insurgente.org/wp-content/uploads/2025/04/taibo-paco-ignacio-pancho-villa-una-biografia-narrativa.pdf#page=362)

## Who would replace Carbajal?

The typewritten sheet puts *socavon livido* between *será nombrado* and the title of Felipe Ángeles. Taibo gives four words in the corresponding gap, *en su lugar el*. Test each word against each codeword using only the 13 existing pairs aligned with the published quotation.

| Codeword | Its reading must sort between | Which of the four words fits? |
|---|---|---|
| *socavon* | *sostenerlo* and *usted* | *su* |
| *livido* | *general* and *no* | *lugar* |

This accounts for the two content-bearing slots without using the memoir's word counts to select the answers. The printed witness supplies *en* before *su* and *el* before the general's title. The telegram has no separate word in either position that alphabetizes as *en* or *el*. The draft could omit them, or a group could include a function word that does not determine its dictionary position. The sheet does not distinguish those possibilities. *Su* and *lugar* both occur on 52 of the memoir's 276 indexed pages, so their presence on p. 160 provides little further discrimination. [Telegram, lines 12–13](transcription.txt) · [Quotation anchors](word-order.tsv)

## Which words fit the page and the grammar?

For each unresolved word we counted distinct alphabetic forms on the secretary's p. 160 whose position lies strictly between the readings of the nearest two established codewords. The first count uses only 13 quotation anchors. The second adds 12 readings already proposed from grammar and the same page counts. Those additional anchors narrow the search under a stronger assumption. The historic order treats *ch*, *ll* and *ñ* as separate letters. The counts ignore case, preserve accents to distinguish *el* from *él*, and keep inflections separate. The page data record frequencies without word order. [Memoir page record](https://babel.hathitrust.org/cgi/pt?id=mdp.39015051122920&seq=190) · [HTRC Extracted Features](https://doi.org/10.13012/PXP0-F135)

| Codeword | Forms within 13-anchor bounds | Forms within 25-anchor bounds | Interpretation |
|---|---:|---:|---|
| *dulixio* | 12 | 2 | Between *ejército* and *elecciones*, the only page forms are *el* (16) and *él* (1). The article fits before the proposed noun *mando*. |
| *aojar* | 14 | 6 | Between *Ángeles* and *armas*, *aprobación* is the only ordinary feminine noun that fits immediately after the printed *la*. The five alternatives are *ante, antiguo, apellidaba, aquel, aquella*. |
| *escandalara* | 23 | 22 | *Expresa* and *federal* both fit the alphabetical interval and can modify a feminine singular noun. Neither is secure in this position. |
| *posesional* | 12 | 3 | *Presidente, pretendía* and *primer* are the only complete page forms between *presidencia* and *principales*. None is a feminine plural adjective agreeing with *elecciones*. |
| *socavon* | 18 | 3 | The three page forms in the narrower interval are *Sr., su, sumamente*. Only *su* fits the possessive in the printed witness. |
| *livido* | 37 | 28 | The page alone allows many words. The printed witness supplies *lugar*, and the independent constraint from alphabetical order assigns it to this codeword. |

**Controls on the two apparent matches.** The article *el* occurs on 257 of the 276 indexed pages. Its frequency on p. 160 has little evidentiary value by itself. The argument for *dulixio* depends on its neighbors and the proposed reading *mando*. For *aojar*, *aprobación* occurs on four indexed pages. A different source list, a compound group, OCR loss, or differences between the original and the memoir could put the actual word outside either observed list.

**Why *escandalara* remains uncertain.** The form already prints *expresa* on line 5. Page 160 has one occurrence of *expresa*. Assigning it to the modifier as well would require two occurrences if the memoir reproduced both clauses verbatim and its indexing were complete. *Federal* occurs twice on the page. The word counts cannot place either instance next to *aprobación*. Alternatives such as *especial, escrita, explícita, favorable* and *espontánea* sort within the bounds but have no complete indexed occurrence on p. 160. *Incondicional* occurs twice on that page and falls outside the interval. An omitted or altered adjective remains possible.

**Why *posesional* remains uncertain.** Both *presidenciales* and *primarias* satisfy the alphabetical and agreement constraints. Neither is indexed on p. 160. *Presidenciales* appears on two other pages of the same volume. A search for each possible split of the word into two exact fragments, each at least two letters long, also gives no pair on p. 160. *Presidencia* is present, but *les* is absent. OCR substitution, a lost fragment and variations between texts remain possible. *Presidente* on the page would make sense with a supplied *de* or *para*, but neither preposition is visible between the two code groups. The current evidence does not justify supplying one.

## A four-entry check on *posesional*

Gaspar y Roig's 1870 dictionary prints both *posen* (the Prussian province) and *posesional*. The four main headings after *Posen* are *posentador, posescudete, posesión, posesional*. If both unmarked groups in the telegram used the same displacement through this list, the proposed reading for *posen*, *presidencia*, would force *posesional* to decode to the fourth heading after *presidencia*. In the main volume those four are *presidente, presidial, presidiar, presidiario*. The last means a prisoner serving a sentence and does not supply an ordinary modifier of *elecciones*. [Cipher headings, pp. 889–890](https://archive.org/details/diccionarioencic02cuesuoft/page/889/mode/2up) · [Plaintext headings, p. 903](https://archive.org/download/diccionarioencic02cuesuoft/page/903_w1450.jpg)

The separately paginated supplement provides a second check. If its headings are interfiled alphabetically, it adds no new heading from *Posen* through *posesional*. After *presidencia* the four are now *presidencial, presidenta, presidente, presidial*. Thus the merged list would predict *presidial*, and places the attractive candidate *presidencial* only one headword forward. These are predictions for two explicit ways of counting the 1870 edition. A differently selected vocabulary could yield a different prediction. [Supplement, p. 13, first column](https://archive.org/download/diccionarioencic02cuesuoft/page/n1410_w1150.jpg)

## Reproducing the tests

Run `python -B check_open_words.py` from this directory. The script reads the existing anchor table and the publicly released unordered page data. It omits open targets from the anchors, compares both anchor sets, and prints document frequencies and split-word checks. The six targets were selected during interpretation. These comparisons measure consistency and narrow alternatives. A second dispatch under the same key would provide a separate test. [Script](check_open_words.py) · [Source-data inventory](data/README.md)
