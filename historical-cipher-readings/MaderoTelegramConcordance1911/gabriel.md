# Gabriel’s telegram of April 27, 1911

The telegram from San Antonio asks the recipient, “Mr Wm Oliphant” in El Paso, to arrange a conversation. Four days later, Gabriel Madero, writing from the same city to the same addressee, gave the visitors’ names and whom they wanted to see. The April form preserves the phrases *hijo dn*, *urgele hablar con*, *preguntele si va* and *aqui* in clear. On May 1 the corresponding names are Manuel Cárdenas, his father Daniel, and Carranza. Miguel Garza Aldape also appears on May 1. [April 27 original](https://visor.cehm.org.mx/assets/docx/fondos/jzd/CMXV/17/1648/2-3/CMXV.17.1648.2-3.0001.jpg) · [May 1 original](https://visor.cehm.org.mx/assets/docx/fondos/jzd/CMXV/17/1674/5-7/CMXV.17.1674.5-7.0001.jpg) · [May 1 in the typed register, no. 103](https://visor.cehm.org.mx/assets/docx/fondos/jzd/CMXV/18/1795/1/CMXV.18.1795.1.0019.jpg)

**Provisional English reading.** Manuel Cárdenas, son of Don Daniel, urgently needs to speak to Carranza. Ask him whether he will go there or wait here. The Spanish wording proposed for the last clause is *pregúntele si va esa o espera aquí*. Telegraphic *esa* can stand for the recipient’s location. A local parallel for the compressed travel wording appears in Carranza’s April 24 telegram, whose period register reads *Hoy saldremos esa*. That different message and key provide a usage example only. The earlier message does not specify which man would travel. [April 24 register entry 88](https://visor.cehm.org.mx/assets/docx/fondos/jzd/CMXV/18/1795/1/CMXV.18.1795.1.0016.jpg) No contemporary decipherment of this particular form has been located.

## The telegram, line for line

The heading gives `145d o 23`, `San Antonio Texas April 27-11`, `Mr Wm Oliphant, Alberta Hotel Room 16` and `Elpaso`. The typed body occupies three lines. The signature is `Gabriel`, followed by `526p`. The right margin bears the pencil note *No se entiende*. Uppercase text in the right column shows the proposed names or the letters predicted from them. Brackets mark editorial additions. [Original form](https://visor.cehm.org.mx/assets/docx/fondos/jzd/CMXV/17/1648/2-3/CMXV.17.1648.2-3.0001.jpg)

| Line | Form | Spanish reading |
|---|---|---|
| 1 | Hdylq gbfvl sgyln pvdhr egblht hijo dn vdble gbgyrsl urgele | MAN[U/E]L CÁRDENAS, hijo [de] don DANIEL, úrgele |
| 2 | hablar con aghle pqpbl qgebyl preguntele si va brhth lnfyr | hablar con CARRANZA. Pregúntele si va ESA?E |
| 3 | btvrh rerbl aqui | S?E?A aquí. |

In line 1 the two three-row fits spell *Manel* or *Manul*. Both are consistent with one missing letter in *Manuel*. The last cipher span straddles the break after line 2, with five plaintext positions on each line.

## What the four spans support

| Span | Cipher pairs | Result and basis |
|---|---|---|
| 1 | HD YL QG BF VL SG YL NP VD HR EG BL HT | Thirteen positions against the fourteen letters of **Manuel Cárdenas**. A single omitted letter is required. Both MANEL CARDENAS and MANUL CARDENAS fit a three-row model. The spelling of the first name remains open. |
| 2 | VD BL EG BG YR SL | **DANIEL**, supplied by the May 1 comparison. Its first three pairs recur in the Cárdenas portion of span 1. |
| 3 | AG HL EP QP BL QG EB YL | **CARRANZA**, supplied by the May 1 comparison. BL, QG and YL recur in the proposed names. |
| 4 | BR HT HL NF YR BT VR HR ER BL | Exact digraphs carried over from the first three spans produce **?SA?E??E?A**, five letters. Grouping equivalent first-coordinate characters raises this to **ESA?ES?E?A**, seven of ten positions. Completing it as *esa o espera* introduces O at NF, P at VR, and R at ER. |

Withholding one proposed name at a time supplies an additional consistency check. Using the other names gives `?AN???A?DENA?` for the first span, `DAN?E?` for DANIEL, and `?A??AN?A` for CARRANZA. A second check cyclically shifts the names independently for each of the fourteen omissions. Four of 8,736 resulting arrangements are consistent, all with the original starting positions. This tests these particular names and alignments and provides no estimate of the probability of a chance match. [Supplementary name controls](check_name_controls.py)

The match uses entire pairs across the form’s five-character telegraph groups. To define equivalent first characters, take two assigned pairs that have the same second character and the same proposed plaintext letter. For instance, BL, HL and YL all give A, placing B, H and Y together. The strongest three-row cases have first-character sets ASV, BHY and ENQ. Because HR and YR both give E, this grouping predicts E at BR. Because HT gives S, it also predicts S at BT. Neither BR nor BT was used to form the groups. The table is an inferred partial model. Its cells are unrelated to the literal values of the G.A. card used on May 1.

The comparison did not require picking a preferred omission. Dropping each of the fourteen letters of MANUELCARDENAS in turn and rejecting contradictory table cells leaves four readings. Omitting U or E produces the two three-row cases. Omitting L or C also fits if additional row classes are allowed. All four predict exactly **ESA?ES?E?A** in span 4. DANIEL and CARRANZA were used to construct the table. Agreement with those names measures consistency, and the seven letters of span 4 are the separate prediction. Three further letter assignments and the full spelling of the opening name remain unverified. [Executable check](check_gabriel.py) · [Raw spans](gabriel.tsv)

The complete cells inferred from the proposed names in the two three-row fits are given below. Column headings are second characters of cipher pairs. A dash is an unobserved cell. F has E for *Manel* and U for *Manul*. The three letters proposed to complete the ending have been excluded from this table.

| Row labels | B | D | F | G | L | P | R | T |
|---|---|---|---|---|---|---|---|---|
| A, S, V | — | D | — | C | L | — | — | — |
| B, H, Y | — | M | E or U | I | A | — | E | S |
| E, N, Q | Z | — | — | N | — | R | — | — |

## Testing the proposed ending

One feature of the proposed ending needs an additional check. In the three-row reading, *R* is already assigned to the ENQ row with second character P in the names. Completing *espera* assigns *R* again on that row with second character R. A strict one-to-one alphabet with P and R in separate columns cannot give both. Column aliases, repeated values, a damaged group or another ending would account for the discrepancy. The archive dossier contains a blank three-row grid, but none of the filled letter-coordinate cards inspected has the inferred ASV, BHY and ENQ rows. A second telegram using those rows would test the proposed ending. [Key dossier, blank grid](https://visor.cehm.org.mx/assets/docx/fondos/jzd/CMXV/16/1557/1/CMXV.16.1557.1.0005.jpg)

### If two second characters can name the same column

Suppose each plaintext letter occupies exactly one cell and a column can have two labels. One contemporary handwritten key has two labels above each column. Its labels differ from those inferred for April 27. [Example in the key dossier](https://visor.cehm.org.mx/assets/docx/fondos/jzd/CMXV/16/1557/1/CMXV.16.1557.1.0011.jpg)

Testing all 14 possible single-letter omissions from *Manuel Cárdenas* gives two fits for the three names alone, *Manel* and *Manul*. Adding *esa o espera* leaves only **MANUL CARDENAS**. With *Manel*, BF and BR both have to give E, which puts F and R in the same column. NF and ER would then occupy the same cell in row ENQ, where the proposed ending requires both O and R. That conflict holds even if the table can have more than three rows. With *Manul*, all 37 positions fit 14 different letters in three rows, provided second characters P and R share a column. [Reproduce the 14 tests](check_coordinate_aliases.py)

A separate telegram under the same key could test predictions that occur nowhere on this form. **EF** or **QF** should give O, **AP** or **VP** should give P, **HP** or **YP** should give E, and **NR** or **QR** should give R. These predictions depend on the proposed ending. The form and the available key cards do not establish the ending independently.

## Earlier work

Daniel Jalkut and the Cyphersolver reviewers transcribed the April 27 form, reported its period pencil note *No se entiende*, and identified the May 1 signature as evidence that “Gabriel” could be Gabriel Madero. They tested the Hernández and G.A. cards and reported that neither read this sheet. They also noticed a gap between entries 93 and 98 in the online register, spanning the April 27 date. The April 27 form appears numbered 94 in pencil, and Mercedes’s April 29 original bears 97. Both numbers fall within this gap. Their public report identified the possible sender. The analysis above tests a further connection between the people named on May 1 and the individual cipher pairs of April 27. [Published sibling notes](https://raw.githubusercontent.com/dbourdeau/cyphersolver/main/targets/duron1911/siblings/reading.md) · [Catalogue entry](https://cyphersolver.com/solve/1462.html) · [April 27 archive description](https://www.cehm.org.mx/Buscador/FichaCompleta/12867?Tipo=A)
