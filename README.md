<!-- public -->
# ciphers

Attempts on famous unsolved ciphers. Mostly negative results, each with the code and test corpus to repeat them.

Worked on with AI tools. Every method is checked against a control it should solve before any claim is made about the real cipher.

| Folder | Cipher | Outcome |
|---|---|---|
| `beale` | Beale ciphers 1 and 3 | Tested as book ciphers against about 7,000 texts. No key found. Control B2 decodes with the Declaration of Independence. Evidence B1 and B3 are not ordinary book ciphers |
| `somerton-man` | Somerton Man ("Tamam Shud") code | Letters fit English word initials, matching earlier work. No source text in a 70-text, 5.3M-word corpus |
| `zodiac` | Zodiac Z13 and Z32, plus suspects | Public evidence names nobody. No suspect's name fits Z13 literally. Z13 and Z32 are too short for any solver: under 200 letters it prefers garbage to the true text |
| `lovisa-ulrika` | Swedish royal cipher letters, 1760s | Partly read. 1,655 groups of a French dispatch transcribed. A passage beyond the surviving clear copy of a 1764 letter recovered. Priority unverified: Jägerskiöld reported deciphering letters in the collection |
| `debosnys` | Henry Debosnys jailhouse cipher, 1882–83 | No key found. Screened 100,000+ French poetry passages and 30,137 songbook passages, with planted controls and held-out lines |
| [historical-cipher-readings](historical-cipher-readings/README.md) | Mexican telegrams, French newspaper ads and related archival studies | Three González Garza documents read with the Hernández card and eleven *Le Figaro* notices deciphered. Includes the original wording, translations and reproduction scripts. |

## Solved

Pancho Villa / Carbajal telegrams, 1914: transcriptions, reconstructed key and checks are in [pancho-villa-telegram-decipherment](https://github.com/ashtonwallen/pancho-villa-telegram-decipherment).

## Running

Most folders are `uv` projects:

```
cd beale
uv run python run_all.py
```

Raw texts and large result files are left out. `DATA.md` and `data-manifest.csv` in each folder list every left-out file with size and SHA-256. The notes and download scripts say where each one came from.

## Notes on the Zodiac folder

The suspect matrix compares published evidence. It does not accuse anyone. Its main finding is that the evidence doesn't support naming a suspect.

## License

Code: MIT. Text and notes: CC BY 4.0.
