# Sources and reproduction

Run these commands from the `historical-cipher-readings` directory with Python 3.10 or later. All checks use the standard library.

| Command | What it does |
|---|---|
| `python verify.py` | Runs 15 checks offline using the transcriptions in the repository, including the 14 new document readings. |
| `python verify.py --restore` | Downloads eight source files from their publishers, verifies their byte counts and SHA-256 hashes, then runs all 20 checks. The downloads total less than 1 MB. |
| `python verify.py --full` | Rechecks those eight local copies and runs all 20 checks offline. |

Five files provide the keys, ciphertext, contemporary clear and previous reading for the Düben comparison. The source URLs are pinned to the Cyphersolver revision used. The study identifies which transcriptions and readings come from Brice Dudout and other project contributors. Three files from the HathiTrust Research Center supply page-level word counts for the Carbajal study. If HTTPS is unavailable for those volumes, the download helper tries the publisher’s rsync service. This needs the `rsync` command locally or in the default Windows Subsystem for Linux distribution. Archive scans are linked at the passages where they are used. The manifest lists the exact download location, size and digest for each file. [Download manifest](data-manifest.csv) · [Düben source credits](LovisaUlrikaCiphers/review-2026-11-29/Sources.md) · [HathiTrust data attribution](CarbajalTelegram1914/data/README.md)

The repository license covers Ashton Allen’s original notes and code. The original manuscripts, facsimiles, published transcriptions, cipher keys and extracted features retain their respective rights and source attributions.
