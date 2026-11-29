<!-- public -->
# ciphers

Attempts at famous unsolved ciphers. Most ended without a solution. Each folder has the code and test texts needed to repeat the work and check it.

Every method is first run on a test case it should be able to solve before any claim is made about the real cipher. Worked on with AI tools.

| Folder | Cipher | Status |
|---|---|---|
| `beale` | Beale ciphers 1 and 3 | No key found. Tested as book ciphers against about 7,000 texts. The same search finds the Declaration of Independence as the key to cipher 2, and the number patterns in 1 and 3 suggest they aren't ordinary book ciphers |
| `somerton-man` | Somerton Man ("Tamam Shud") code | No source found. The letters do look like the first letters of English words, as earlier work said, but none of 70 texts (5.3 million words) matches |
| `zodiac` | Zodiac Z13 and Z32, and the suspects | Unsolved. The public evidence doesn't identify anyone, and no suspect's name fits Z13 as written. Both ciphers are too short to solve reliably, since below about 200 letters solvers score nonsense higher than the real text |
| `lovisa-ulrika` | Queen Lovisa Ulrika's cipher letters, 1760s | Partly read. Transcribed 1,655 number groups from a French dispatch and recovered a passage that goes further than the surviving plain copy of a 1764 letter. The historian Jägerskiöld reported deciphering letters from this collection, so how much is new isn't settled |
| `debosnys` | Henry Debosnys jailhouse cipher, 1882–83 | No key found. Screened over 100,000 French poetry passages and 30,137 songbook passages. Test texts hidden in the collection were found every time |
| [historical-cipher-readings](historical-cipher-readings/README.md) | Mexican telegrams, French newspaper ads and related archival studies | Three González Garza documents read with the Hernández card and eleven *Le Figaro* notices deciphered. Includes the original wording, translations and reproduction scripts. |

## Solved

The 1914 Pancho Villa and Carbajal telegrams have their own repo with the transcriptions, the rebuilt key and the checks: [pancho-villa-telegram-decipherment](https://github.com/ashtonwallen/pancho-villa-telegram-decipherment).

## Running

Most folders are `uv` projects:

```
cd beale
uv run python run_all.py
```

Raw texts and large result files aren't in the repo. `DATA.md` and `data-manifest.csv` in each folder list every missing file with its size and SHA-256 hash, and the notes and download scripts say where to get them.

## Zodiac suspects

The suspect comparison lays out the published evidence side by side. It doesn't accuse anyone, and the main thing it shows is that the evidence isn't enough to name a suspect.

## License

Code is MIT. Text and notes are CC BY 4.0.
