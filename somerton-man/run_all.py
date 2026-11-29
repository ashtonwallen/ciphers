"""Rerun the whole pipeline: uv run python run_all.py [n_null]

fetch (skips files already downloaded) -> baseline -> search -> cipher -> other -> summarize.
"""
import subprocess
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent / "src"
n_null = sys.argv[1] if len(sys.argv) > 1 else "500"
steps = [["fetch.py"], ["baseline.py"], ["search.py", n_null], ["cipher.py"], ["other.py"], ["summarize.py"]]
for step in steps:
    print(f"== {' '.join(step)}", flush=True)
    subprocess.run([sys.executable, *step], cwd=SRC, check=True)
