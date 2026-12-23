"""Create the synthetic overview and four small tables in a new directory."""

import argparse
import hashlib
import os
from pathlib import Path

os.environ.setdefault("LOKY_MAX_CPU_COUNT", "1")

import pandas as pd

from src.urban_rain.analysis import analyze
from src.urban_rain.figures import overview

BASE = Path(__file__).resolve().parent
DATA = BASE / "examples" / "synthetic_panel.csv"


def run(out):
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        raise ValueError("Choose a new or empty folder using --out. Existing results are preserved.")
    tables = analyze(pd.read_csv(DATA))
    out.mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        table.to_csv(out / f"{name}.csv", index=False, float_format="%.10g", mode="x")
    overview(out, tables["patterns"], tables["changes"], tables["shares"])
    print("SYNTHETIC DEMO  /  144 fictional cities, 2000–2019")
    print("Output:", out.resolve())
    print("Example SHA-256:", hashlib.sha256(DATA.read_bytes()).hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=BASE / "results" / "demo")
    args = parser.parse_args()
    try:
        run(args.out)
    except (ValueError, OSError, ArithmeticError) as exc:
        parser.error(str(exc))
