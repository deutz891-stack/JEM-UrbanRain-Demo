"""An original summary graphic built directly from the computed tables."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

from .analysis import GROUPS, X

INK = "#132d44"
MUTED = "#4e6678"
RULE = "#dfe8eb"
COLORS = ["#36889a", "#3d629e", "#664e8b", "#d1683d"]
CLIMATE = "#257c79"
URBAN = "#d1683d"


def _style(ax, title, axis="x"):
    ax.set_title(title, loc="left", fontsize=12.8, weight="bold", pad=16, color=INK)
    ax.set_axisbelow(True)
    ax.grid(axis=axis, color=RULE, linewidth=0.75)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0, pad=6, labelsize=9, colors=MUTED)


def _save(fig, folder, name):
    fig.savefig(
        folder / (name + ".png"),
        dpi=160,
        facecolor="white",
        metadata={"Software": "JEM-UrbanRain-Demo"},
    )
    plt.close(fig)


def overview(folder, centers, cities, shares):
    fig = plt.figure(figsize=(14, 8.7))
    fig.text(
        0.081,
        0.929,
        "Urban development and extreme rainfall",
        fontsize=22,
        color=INK,
        weight="bold",
    )
    tag = "SYNTHETIC EXAMPLE"
    fig.text(
        0.957,
        0.94,
        tag,
        ha="right",
        fontsize=10,
        color=URBAN,
        weight="bold",
    )
    n = cities.delta_R95p.count()
    fig.text(
        0.081,
        0.888,
        f"{n:,} fictional cities     /     2000–2004 vs 2015–2019     /     R95p measures annual rain above the wet-day 95th percentile threshold.",
        fontsize=10.5,
        color=MUTED,
    )
    layout = fig.add_gridspec(
        2,
        2,
        left=0.106,
        right=0.958,
        top=0.793,
        bottom=0.117,
        hspace=0.535,
        wspace=0.37,
        width_ratios=[1, 1.1],
    )
    left = fig.add_subplot(layout[0, 0])
    _style(left, "A     Urban surface trajectories", "both")
    xs = centers[["UI_IS", "UI_ES"]].to_numpy() * 100
    ys = centers[["VI_IS", "VI_ES"]].to_numpy()
    for i, row in centers.iterrows():
        xx, yy = xs[i], ys[i]
        left.plot(xx, yy, lw=2.6, c=COLORS[i], zorder=2)
        left.scatter(
            xx, yy, facecolors=["white", COLORS[i]], edgecolors=COLORS[i], s=61, lw=2, zorder=3
        )
        rapid = row.pattern == "Rapid Growth"
        left.annotate(
            row.pattern,
            (xx[1], yy[1]),
            xytext=(-1, -14) if rapid else (9, 0),
            textcoords="offset points",
            va="center",
            ha="right" if rapid else "left",
            fontsize=9.5,
            weight="bold",
            color=COLORS[i],
        )
    left.set_xlim(max(0, xs.min() - 6), xs.max() + 23)
    left.set_ylim(ys.min() - 0.03, ys.max() + 0.03)
    left.set_xlabel(
        "Impervious surface (%)    ·    Open = initial, filled = end",
        labelpad=7,
        color=MUTED,
        fontsize=9,
    )
    left.set_ylabel("Vegetation index", color=MUTED, fontsize=9)
    upper = fig.add_subplot(layout[0, 1])
    _style(upper, "B     Change in annual R95p")
    upper.axvline(0, color="#8b99a4", lw=1.1, ls=(0, (3, 3)))
    bounds = [0.0]
    for i, group in enumerate(GROUPS):
        values = cities.loc[cities.pattern == group, "delta_R95p"].dropna()
        lo, q1, med, q3, hi = values.quantile([0.05, 0.25, 0.5, 0.75, 0.95])
        upper.plot([lo, hi], [i, i], lw=1.5, c=COLORS[i])
        upper.plot([q1, q3], [i, i], lw=10, c=COLORS[i], solid_capstyle="round")
        upper.scatter([med], [i], s=39, c="white", edgecolors=COLORS[i], zorder=3)
        upper.annotate(
            f"{med:+.1f}",
            (hi, i),
            xytext=(8, 0),
            textcoords="offset points",
            va="center",
            color=INK,
            fontsize=9.5,
        )
        bounds.extend([lo, hi])
    extent = max(np.ptp(bounds), 1.0)
    upper.set_xlim(min(bounds) - 0.04 * extent, max(bounds) + 0.18 * extent)
    upper.set_yticks(range(4), GROUPS)
    upper.set_ylim(3.65, -0.65)
    upper.set_xlabel(
        "Median (mm)    ·    Thick = IQR, thin = 5th–95th percentiles",
        fontsize=9,
        color=MUTED,
        labelpad=7,
    )
    bottom = fig.add_subplot(layout[1, 0])
    _style(bottom, "C     Contributions across all cities")
    rows = shares.loc[(shares.group == "Global") & (shares.model == "window_ols")].sort_values(
        "share_pct"
    )
    for i, r in enumerate(rows.itertuples()):
        color = URBAN if r.domain == "Urban" else CLIMATE
        bottom.barh(i, r.share_pct, color=color, height=0.59)
        end = r.share_pct
        bottom.annotate(
            f"{r.share_pct:.1f}%",
            (end, i),
            xytext=(7, 0),
            textcoords="offset points",
            va="center",
            color=INK,
            fontsize=9,
        )
    bottom.set_yticks(range(6), rows.variable.str.replace("_anomaly", "", regex=False))
    bottom.xaxis.set_major_formatter(mtick.PercentFormatter(xmax=100, decimals=0))
    bottom.set_xlim(0, max(12, rows.share_pct.max() * 1.24))
    bottom.set_xlabel("Shapley share of explained variance", color=MUTED, fontsize=9, labelpad=7)
    right = fig.add_subplot(layout[1, 1])
    _style(right, "D     Within-pattern shares (%)")
    right.grid(False)
    matrix = (
        shares.loc[(shares.group != "Global") & (shares.model == "window_ols")]
        .pivot(index="group", columns="variable", values="share_pct")
        .loc[GROUPS, X]
    )
    cmap = LinearSegmentedColormap.from_list("teal", ["#eef6f6", "#9bceca", "#317d84", "#123c52"])
    scale = matrix.to_numpy().max()
    right.imshow(matrix, aspect="auto", cmap=cmap, vmin=0, vmax=scale)
    for (r, c), v in np.ndenumerate(matrix.to_numpy()):
        right.text(
            c,
            r,
            f"{v:.1f}",
            ha="center",
            va="center",
            color="white" if v > 0.58 * scale else INK,
            fontsize=10,
        )
    right.set_xticks(range(6), [k.replace("_anomaly", "") for k in X])
    right.set_yticks(range(4), GROUPS)
    right.set_xticks(np.arange(0.5, 5), minor=True)
    right.set_yticks(np.arange(0.5, 3), minor=True)
    right.grid(which="minor", color="white", lw=2)
    right.tick_params(which="minor", length=0)
    right.set_xlabel(
        "UI and VI describe urban surfaces. Other columns are climate anomalies.",
        color=MUTED,
        fontsize=9,
        labelpad=7,
    )
    footer = "This example uses only simulated values."
    fig.text(
        0.081,
        0.027,
        footer + "   Panels C–D use window differences and describe associations.",
        color=MUTED,
        fontsize=9,
    )
    _save(fig, folder, "overview")
