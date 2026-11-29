# The two Bonilla telegrams in CEHM file 3231

Francisco Villa's first telegram to General Fidel Ávila promises a decision about Engineer Bonilla shortly. The second authorizes Ávila to employ him as an adviser at Juárez military headquarters while Villa looks for a more important post for him. An El Paso newspaper subsequently names the man as **Manuel Bonilla** and reports that he served as adviser to the commander at Juárez. The identification brings two short coded passages together with a report of what happened afterward. [First original](https://visor.cehm.org.mx/assets/docx/fondos/jzd/CMXV/33/3231/1-2/CMXV.33.3231.1-2.0001.jpg) · [Second original](https://visor.cehm.org.mx/assets/docx/fondos/jzd/CMXV/33/3231/2-2/CMXV.33.3231.2-2.0001.jpg) · [El Paso Morning Times, June 29, 1914, p. 3](https://texashistory.unt.edu/ark:/67531/metapth197070/m1/3/)

## The two messages

**CMXV.33.3231.1-2.** The typed heading gives Torreón, day 13, Ciudad Juárez and 10 PM. The year 1914 is added in ink. The heading has no visible month. The companion message and their subject suggest May 13. In English, Villa says that Ávila can take González Garza to Chihuahua as proposed, and that Villa will shortly tell Ávila his decision about Engineer Bonilla. The cipher bridges the clear Spanish words *en cuanto* and *breve*. The second scan shows the printed telegram form on the other side. [Archive record 13155](https://www.cehm.org.mx/Buscador/FichaCompleta/13155?tipo=A) · [Reverse](https://visor.cehm.org.mx/assets/docx/fondos/jzd/CMXV/33/3231/1-2/CMXV.33.3231.1-2.0002.jpg)

| Code groups on the sheet | Literal key output | Reading |
|---|---|---|
| 66 51 / 67 22 65 / 13 55 82 67 29 16 / 62 82 | AL / ING / BONILLA / EN | al Ing. Bonilla en |

**CMXV.33.3231.2-2.** The manuscript gives Hipólito and 5/16-14. Villa tells Ávila he may employ the engineer as *Secretario Consultor de Jefatura de Armas* at Juárez, while reserving a more important post for him. The clear words *Puede utilizar* precede the numbers and *Secretario* follows them. [Archive record 13156](https://www.cehm.org.mx/Buscador/FichaCompleta/13156?tipo=A) · [Manuscript](https://visor.cehm.org.mx/assets/docx/fondos/jzd/CMXV/33/3231/2-2/CMXV.33.3231.2-2.0001.jpg)

| Code groups on the sheet | Literal key output | Reading |
|---|---|---|
| 66 51 / 67 22 15 / 63 85 22 17 29 96 / 11 25 24 85 | AL / ING / BONILLA / COMO | al Ing. Bonilla como |

Slashes in these tables are editorial word divisions. Both scans have pencil strokes between several individual numerals. Each coded passage comprises four words, counting the abbreviation *Ing.* as one. The frozen June key and its row projections cover 11 of 13 positions in the first and 13 of 15 in the second. These values yield three complete words in each. Two holes in each instance of the surname require B and LL. Groups 13 and 63 represent B in the two forms, and group 29 represents LL in both. With these three contextual values, the key accounts for all 28 number positions and all eight word occurrences. The two readings of the same surname share evidence.

## What can be credited

Ashton Allen's earlier public evidence already contains both number strings, their readings and the three Bonilla assignments. The Cyphersolver maintainer credited the March 3 and June 15 letters under `villa1914`. The May telegrams served as evidence for that work. This supplement presents the May texts as individual documents, verifies every number on both originals and adds a contemporary check on the identity and the assignment described. [Earlier key and May readings](https://github.com/ashtonwallen/pancho-villa-telegram-decipherment/blob/0dc067a460fc66a9e36eb6c796ab7a4ba86d4779/decode-result.json) · [Maintainer's credit](https://github.com/dbourdeau/cyphersolver/issues/845) · [Current target notes](https://raw.githubusercontent.com/dbourdeau/cyphersolver/main/targets/villa1914/NOTES.md)

The June 29 newspaper independently names Manuel, identifies him as a trained engineer and describes him as legal adviser to Colonel Ornelas, commander at Juárez. It says he came from Sinaloa to take the position around the time Ávila left to become governor. The first name is supplied by this report. A July diplomatic record also identifies Engineer Manuel Bonilla among the participants in the Torreón talks. [June newspaper](https://texashistory.unt.edu/ark:/67531/metapth197070/m1/3/) · [July diplomatic record](https://history.state.gov/historicaldocuments/frus1914/d814)

Run `python replay.py` in this folder to reproduce the incomplete June-key readings and both completed runs. The surname supplied three values to the published key, so the completed replay measures consistency. The June newspaper supplies the independent check.
