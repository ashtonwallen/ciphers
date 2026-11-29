"""Repeat the historical cipher checks. Requires Python 3.10 or later."""

import argparse
import csv
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from urllib.error import URLError
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parent
MADERO = "MaderoTelegramConcordance1911"
CARBAJAL = "CarbajalTelegram1914"
SWEDISH = "LovisaUlrikaCiphers/review-2026-11-29"
STUDIES = "CyphersolverPortfolio"

OFFLINE = (
    (MADERO, "verify.py"), (MADERO, "check_gabriel.py"),
    (MADERO, "check_name_controls.py"), (MADERO, "check_coordinate_aliases.py"),
    (CARBAJAL, "check_cipher_word_count.py"), (CARBAJAL, "check_order.py"),
    (f"{STUDIES}/bonilla", "replay.py"), (f"{STUDIES}/franklin", "collate.py"),
    (f"{STUDIES}/franklin", "collate.py", "--alignment"),
    (f"{STUDIES}/complete-argonne", "check.py"), (f"{STUDIES}/complete-press", "verify.py"),
    (f"{STUDIES}/complete-numeric", "verify.py"), (f"{STUDIES}/complete-mexico", "hernandez.py"),
    (f"{STUDIES}/complete-mexico", "april19.py"),
    (f"{STUDIES}/complete-catalogue", "check_frankfurt_3700.py"),
)
WITH_SOURCES = (
    (CARBAJAL, "check_open_words.py"), (CARBAJAL, "check_memoir.py", "--amaya"),
    (SWEDISH, "check.py"), (SWEDISH, "check_march_lines.py"), (SWEDISH, "check_march_values.py"),
)


def verify_input(data, row):
    if len(data) != int(row["bytes"]) or hashlib.sha256(data).hexdigest() != row["sha256"]:
        raise ValueError(f"File does not match the published SHA-256: {row['path']}")


def fetch_input(row):
    url = row["url"]
    try:
        with urlopen(url, timeout=30) as response:
            return response.read(int(row["bytes"]) + 1)
    except URLError:
        prefix = "https://data.analytics.hathitrust.org/features-2025.04/"
        if not url.startswith(prefix):
            raise
    # HTRC also publishes the same individual volumes through its rsync service.
    source = "data.analytics.hathitrust.org::features-2025.04/" + url.removeprefix(prefix)
    with tempfile.TemporaryDirectory() as folder:
        output = Path(folder) / "volume.bz2"
        if shutil.which("rsync"):
            command = ["rsync", "--timeout=30", source, output.name]
        elif os.name == "nt" and shutil.which("wsl"):
            converted = subprocess.check_output(
                ["wsl", "--cd", "/", "--exec", "wslpath", "-u", str(output)], encoding="utf-8",
            ).strip()
            command = ["wsl", "--cd", "/", "--exec", "rsync", "--timeout=30", source, converted]
        else:
            raise RuntimeError(f"HTTPS unavailable. Install rsync or download {source} as {row['path']}.")
        subprocess.run(command, cwd=folder, check=True, timeout=75)
        return output.read_bytes()


def check_sources(restore):
    with (ROOT / "data-manifest.csv").open(encoding="utf-8", newline="") as source:
        rows = list(csv.DictReader(source))
    for row in rows:
        path = ROOT / row["path"]
        if not path.resolve().is_relative_to(ROOT):
            raise ValueError(f"Invalid path in manifest: {row['path']}")
        if path.exists():
            verify_input(path.read_bytes(), row)
            continue
        if not restore:
            raise FileNotFoundError(f"Missing {row['path']}. Run python verify.py --restore.")
        data = fetch_input(row)
        verify_input(data, row)
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp:
            staged = Path(temp.name)
            temp.write(data)
        try:
            os.replace(staged, path)
        finally:
            staged.unlink(missing_ok=True)
        print(f"Restored {row['path']}")
    print(f"Verified all {len(rows)} external inputs.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--restore", action="store_true", help="Download missing sources and run every check.")
    mode.add_argument("--full", action="store_true", help="Verify restored sources and run every check offline.")
    args = parser.parse_args()
    jobs = OFFLINE
    if args.restore or args.full:
        check_sources(args.restore)
        jobs += WITH_SOURCES
    for folder, script, *arguments in jobs:
        path = ROOT / folder
        result = subprocess.run(
            [sys.executable, "-E", "-B", "-X", "utf8", script, *arguments],
            cwd=path, capture_output=True, encoding="utf-8",
        )
        if result.returncode:
            raise RuntimeError(f"{folder}/{script} failed\n{result.stdout}\n{result.stderr}")
        if (folder, script) == (SWEDISH, "check.py"):
            expected = (path / "results.txt").read_text(encoding="utf-8-sig")
            if expected.strip() != result.stdout.strip():
                raise ValueError("Swedish check differs from the saved result.")
        print("Passed", f"{folder}/{script}", *arguments)
    print(f"{len(jobs)} checks passed.")


if __name__ == "__main__":
    main()
