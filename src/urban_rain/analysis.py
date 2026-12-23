"""Four teaching steps for a balanced, simulated urban panel."""

from math import comb

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

CITY, YEAR, Y = "ORIG_FID", "year", "R95p"
X = ["UI", "VI", "AI_anomaly", "MAT_anomaly", "PDSI_anomaly", "VPD_anomaly"]
GROUPS = ["Low UI", "Medium UI", "High UI", "Rapid Growth"]


def period_means(panel):
    """Create one initial and one final five-year average per fictional city."""
    if panel.duplicated([CITY, YEAR]).any() or panel[[CITY, YEAR, Y, *X]].isna().any().any():
        raise ValueError("The example requires unique, complete city-year records.")
    if set(panel[YEAR]) != set(range(2000, 2020)) or not panel.groupby(CITY).size().eq(20).all():
        raise ValueError("The example requires a balanced panel covering 2000–2019.")
    if not np.isfinite(panel[[Y, *X]].to_numpy()).all():
        raise ValueError("All indicators must be finite.")
    initial = panel[panel.year <= 2004].groupby(CITY)[[Y, *X]].mean()
    end = panel[panel.year >= 2015].groupby(CITY)[[Y, *X]].mean()
    return initial, end


def patterns(initial, end):
    """Combine level and change features, then name groups by their centroids."""
    ui_vi = ["UI", "VI"]
    features = pd.concat(
        [initial[ui_vi].add_suffix("_IS"), end[ui_vi].add_suffix("_ES"),
         (end - initial)[ui_vi].add_suffix("_diff")], axis=1
    )
    z = StandardScaler().fit_transform(features)
    with threadpool_limits(limits=1):
        cluster = KMeans(n_clusters=4, random_state=42, n_init=10).fit_predict(z)
    means = features.groupby(cluster).mean()
    rapid = means.UI_diff.idxmax()
    names = dict(zip([*means.drop(rapid).sort_values("UI_IS").index, rapid], GROUPS))
    label = pd.Series(cluster, index=features.index).map(names).rename("pattern")
    centers = features.groupby(label).mean().loc[GROUPS]
    centers["cities"] = label.value_counts()
    return label, centers.reset_index()


def panel_slopes(panel):
    """Remove city and year averages. This shortcut requires a balanced panel."""
    z = panel[X].apply(lambda v: (v - v.mean()) / v.std())
    z[Y] = panel[Y]
    adjusted = (
        z - z.groupby(panel[CITY]).transform("mean")
        - z.groupby(panel[YEAR]).transform("mean") + z.mean()
    )
    beta, _, rank, _ = np.linalg.lstsq(adjusted[X], adjusted[Y], rcond=None)
    if rank < len(X):
        raise ValueError("Predictors are collinear after removing city and year effects.")
    return pd.DataFrame({"variable": X, "mm_per_sd": beta})


def contributions(delta, group):
    """Allocate R² by averaging each predictor's gain over all subset orders."""
    x = (delta[X] - delta[X].mean()).to_numpy()
    y = (delta[Y] - delta[Y].mean()).to_numpy()
    p = len(X)
    scores = np.zeros(2**p)
    if y @ y <= 0:
        raise ValueError("Variance shares require a varying outcome.")
    for mask in range(1, len(scores)):
        subset = x[:, [j for j in range(p) if mask & (1 << j)]]
        fit = subset @ np.linalg.lstsq(subset, y, rcond=None)[0]
        scores[mask] = (fit @ fit) / (y @ y)
    gains = np.zeros(p)
    for j in range(p):
        for mask, base in enumerate(scores):
            if not mask & (1 << j):
                weight = 1 / (p * comb(p - 1, mask.bit_count()))
                gains[j] += weight * (scores[mask | (1 << j)] - base)
    if scores[-1] < 1e-12 or not np.isclose(gains.sum(), scores[-1]):
        raise ArithmeticError("Cannot partition this model's explained variance.")
    return pd.DataFrame({
        "group": group, "model": "window_ols", "variable": X,
        "domain": ["Urban"] * 2 + ["Climate"] * 4,
        "shapley_r2": gains, "model_r2": scores[-1], "share_pct": 100 * gains / scores[-1],
    })


def analyze(panel):
    initial, end = period_means(panel)
    label, centers = patterns(initial, end)
    delta = end - initial
    cities = delta[[Y]].rename(columns={Y: "delta_R95p"}).join(label)
    shares = [contributions(delta, "Global")]
    shares.extend(contributions(delta[label == name], name) for name in GROUPS)
    return {
        "patterns": centers, "changes": cities.reset_index(),
        "fixed_effects": panel_slopes(panel),
        "shares": pd.concat(shares, ignore_index=True),
    }
