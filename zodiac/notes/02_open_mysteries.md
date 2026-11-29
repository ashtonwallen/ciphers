# Open Zodiac puzzles

Compiled 2026-11-26. Sources with URLs: `sources/puzzles_sources.md`. Cipher data: `../data/transcriptions.md`.

| Puzzle | What it is | Tractable? | Attempt here | Result |
|---|---|---|---|---|
| **Z408** (Jul 1969) | Homophonic cipher, solved 1969 by Donald and Bettye Harden | Solved | Used as control | Last 18 letters (EBEORIETEMETHHPITI) are filler under the true key |
| **Z340** (Nov 1969) | Homophonic + diagonal transposition | Solved Dec 2020 (Oranchak, Blake, Van Eycke; FBI confirmed Dec 11, 2020; paper arXiv:2403.17350) | Used as control | No name in it |
| **Z13** "My name is" (Apr 20, 1970) | 13 glyphs, 8 distinct | Not uniquely solvable, but the literal reading is a sharp filter | Yes: `03_z13.md` | No suspect name fits the literal pattern; under looser readings fits are cheap |
| **Z32** map code (Jun 26, 1970) | 32 glyphs, 29 distinct, with Phillips 66 map, Mt. Diablo crosshair, "0 is to be set to Mag. N.", and the Jul 26 PS "Radians & # inches along the radians" | No, as a cipher alone | Yes: `04_z32.md` | 7,548 distinct book passages fit its pattern; radian geometry doesn't hold |
| Halloween card (Oct 27, 1970) | Commercial skeleton card to Paul Avery: "Peek-a-boo, you are doomed!", "14" / "4-TEEN", PARADICE x SLAVES cross with "By FIRE / GUN / KNIFE / ROPE", a "VF"-like symbol | Not a cipher; no testable content | Reviewed only | Hidden-message readings (Cassiopeia, "STINE" by a +9 shift through the Z408 key, VF-4 code) all need free choices; none checkable |
| Lake Berryessa car door (Sep 27, 1969) | Crosshair, then "Vallejo / 12-20-68 / 7-4-69 / Sept 27-69-6:30 / by knife" | Not a puzzle | Reviewed | Its value is as proof the killer did the two Vallejo attacks; nothing hidden in it is documented |
| Oct 5, 1970 postcard | Cut-and-paste card with 13 punched holes and a cross | Not testable | Reviewed | Often confused with the Halloween card |
| Mt. Diablo radians | Penn's theory that sites lie on radian angles from Mt. Diablo | Testable geometry | Yes: `tools/radians.py`, in `04_z32.md` | Closest pair 60.5 deg, not 57.3; random sites do as well 31% of the time |

## Disputed attributions (standing as of Nov 2026)

| Case or item | Evidence for Zodiac | Evidence against | Standing |
|---|---|---|---|
| **Cheri Jo Bates**, Riverside, Oct 30, 1966 | Typed "Confession" (Nov 1966); desk poem (Morrill thought Zodiac wrote it); three "Bates had to die" letters (Apr 1967) with a Z-like mark; Zodiac's Mar 1971 LA Times letter claims "Riverside activity" | Riverside PD (2021, repeated Nov 2026): not a Zodiac case, a local suspect who knew Bates is their focus; in 2020 RPD and FBI genealogy traced a 1967 Bates letter to a teen hoaxer, which articles don't specify fully | Murder probably not Zodiac; the 1971 claim may be opportunistic; which letters the hoax finding covers is unclear |
| **Kathleen Johns**, Mar 22, 1970 | Zodiac's Jul 24, 1970 letter describes the ride; she recognized the Stine sketch that night | Her accounts changed; letter could be an opportunistic claim | Widely accepted as a likely Zodiac encounter |
| **Donna Lass**, Sep 6, 1970 | Mar 1971 collage postcard ("Sought Victim 12", crosshair) | Authorship unproven; remains identified by DNA in 2023 give no Zodiac link | Possible |
| **1974 "Exorcist" letter** ("Me = 37, SFPD = 0") | Accepted by police | Some question the envelope copying 1970 details | Accepted; source of the "37" claim |
| 1974 SLA, "Citizen", "Red Phantom" letters | Tone; Rodelli argues genuine | Handwriting not authenticated | Disputed |
| 1978 letter | Looks like Zodiac's hand | Toschi-hoax suspicion (SFPD concluded he didn't write it) | Doubtful |
| **Domingos and Edwards**, Gaviota, 1963 | .22 Winchester ammunition match; sheriff in 1972 thought a link "highly probable" | Nothing else | Speculative |
| Swindles, San Diego, 1964 | Investigated | Ballistics didn't match | Probably not |
| Santa Rosa hitchhiker murders, 1972-73 | Investigated | No link | Unproven |
| 1990 Eureka Christmas card | — | Examiner: not authentic | Rejected |

Police count: 5 killed (Faraday, Jensen, Ferrin, Shepard, Stine), 2 survivors (Mageau, Hartnell).
