"""Build an artificial city panel. No observation or coordinate comes from the study."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd


def artificial(seed=1729):
    rng = np.random.default_rng(seed)
    rows = []
    # Starting levels and end-to-end shifts chosen to illustrate four pathways.
    scenarios = [
        (0.14, 0.21, 0.06, 0.018),
        (0.37, 0.35, 0.08, 0.002),
        (0.62, 0.24, 0.07, -0.004),
        (0.28, 0.30, 0.36, -0.069),
    ]
    for i in range(144):
        start_u, start_v, du, dv = scenarios[i % 4]
        start_u += rng.normal(0, 0.022)
        start_v += rng.normal(0, 0.018)
        du += rng.normal(0, 0.018)
        dv += rng.normal(0, 0.009)
        area = [30, 110, 290][i % 3] + rng.uniform(-12, 12)
        zone = 1 + (i // 4) % 4
        region = (i // 2) % 7
        offset = rng.normal(0, 44)
        trajectory = rng.normal(0, 1, 4)
        for year in range(2000, 2020):
            t = (year - 2000) / 19
            ui = start_u + du * t + rng.normal(0, 0.004)
            vi = start_v + dv * t + rng.normal(0, 0.008)
            ai, mat, pdsi, vpd = trajectory * t + rng.normal(0, 0.7, 4)
            ai *= 0.028
            vpd = 3 * vpd + 0.5 * mat
            rain = (
                510
                + offset
                + 175 * ui
                - 230 * vi
                + 710 * ai
                + 9 * mat
                + 17 * pdsi
                - 3 * vpd
                + 38 * t
                + rng.normal(0, 28)
            )
            rows.append([10001 + i, year, ui, vi, rain, ai, mat, pdsi, vpd, area, zone, region])
    return pd.DataFrame(
        rows,
        columns=[
            "ORIG_FID",
            "year",
            "UI",
            "VI",
            "R95p",
            "AI_anomaly",
            "MAT_anomaly",
            "PDSI_anomaly",
            "VPD_anomaly",
            "urban_area",
            "major_koppen",
            "region",
        ],
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    artificial().to_csv(args.out, index=False, float_format="%.9f", lineterminator="\n", mode="x")


if __name__ == "__main__":
    main()
