<!-- public -->
# ciphers

Tests and transcriptions for historical ciphers. Each folder has the code and test texts needed to check the results.

Each method is checked against a known answer before it runs on the original ciphertext. AI tools helped with the work.

| Folder | Cipher | Status |
|---|---|---|
| [beale](beale/) | Beale ciphers 1 and 3 | About 7,000 texts tried as book keys with no match. The same search recovers the Declaration of Independence as the key to cipher 2. The number patterns in 1 and 3 look unlike an ordinary book cipher. |
| [somerton-man](somerton-man/) | Somerton Man (Tamam Shud) code | The letters look like English word initials, as earlier work suggests. A search of 70 texts with 5.3 million words found no match. |
| [zodiac](zodiac/) | Zodiac Z13 and Z32 | Neither has a reliable reading. Below about 200 letters in these tests, solvers ranked gibberish higher than the plaintext. No suspect's name fits Z13 as written. |
| [lovisa-ulrika](lovisa-ulrika/) | Queen Lovisa Ulrika's cipher letters, 1760s | Transcribed 1,655 number groups from a French dispatch and read past the end of the surviving plaintext copy of a 1764 letter. Jägerskiöld reported deciphering letters from the same collection. The overlap with his work is unclear. |
| [debosnys](debosnys/) | Henry Debosnys's jailhouse cipher, 1882–83 | Searched more than 100,000 passages of French poetry and 30,137 songbook passages. The search found every planted test passage and no source for the cipher. |
| [historical-cipher-readings](historical-cipher-readings/README.md) | Mexican telegrams and French newspaper notices | Read three González Garza documents with the surviving Hernández card and deciphered eleven *Le Figaro* notices. The folder has the original wording, translations, and scripts. |

## Pancho Villa and Carbajal telegrams

The proposed readings, reconstructed key, and checks for the 1914 telegrams are in [pancho-villa-telegram-decipherment](https://github.com/ashtonwallen/pancho-villa-telegram-decipherment).

## Run the checks

Most folders use `uv`. To run the Beale checks:

```
cd beale
uv run python run_all.py
```

For raw texts and large result files, see `DATA.md` and `data-manifest.csv` in each folder. The manifests give file sizes and SHA-256 hashes. The notes and download scripts give the sources.

## Zodiac suspects

The suspect comparison reviews the published evidence. It leaves the Zodiac's identity open.

## License

Code is MIT. Text and notes are CC BY 4.0.
