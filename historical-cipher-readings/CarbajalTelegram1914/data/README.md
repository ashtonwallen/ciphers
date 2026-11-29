# Data provenance

The three compressed JSON files are unmodified volume records from the HathiTrust Research Center's *Extracted Features Dataset*, version 2.5 (2025), by John A. Walsh and colleagues. They contain measurement data including unordered word counts for each scanned page. The publisher released the dataset under Creative Commons Attribution 4.0 International. [Dataset DOI](https://doi.org/10.13012/PXP0-F135) · [Publisher documentation and attribution](https://htrc.atlassian.net/wiki/spaces/COM/pages/975306753/Extracted+Features+v.2.5) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

| File | Work | SHA-256 |
|---|---|---|
| mdp.39015051122920.json.bz2 | Aguirre Benavides, Michigan copy | `bbce497c04202549324bc11aeb64a21b3f3ea0bd81c5a33bb60525ab49890e89` |
| mdp.39015019044000.json.bz2 | Amaya, Michigan copy | `47080153984dcb871d111b3e1d49545ea4d43732e3643b9ce659f2f49503840b` |
| txu.059173022896809.json.bz2 | Amaya, Texas copy | `64b77520dc4003e572ca3ef6b3f407d8f15af1e96bb9c58345798f61f051f7cc` |

The scripts in the parent directory use Python 3 and its standard library. Running the following commands from the project directory reproduces the book counts and the ordering tests after restoring the three source files using the [public reproduction instructions](../../DATA.md).

```sh
python check_memoir.py --amaya
python check_order.py
```

For the original volume files, the publisher's rsync module is `data.analytics.hathitrust.org::features-2025.04`. The paths are `mdp/31522/mdp.39015051122920.json.bz2`, `mdp/31140/mdp.39015019044000.json.bz2` and `txu/01088/txu.059173022896809.json.bz2`. [HTRC download instructions](https://htrc.atlassian.net/wiki/spaces/COM/pages/43288147)
