"""Publication figures with no browser, token or map-tile dependency."""

from pathlib import Path
import os
import tempfile

# Keep Matplotlib's font cache inside a writable temporary directory.
os.environ.setdefault("MPLCONFIGDIR", str(Path(tempfile.gettempdir()) / "idav-matplotlib"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize, LinearSegmentedColormap
from matplotlib.ticker import FuncFormatter
import geopandas as gpd
import numpy as np


TEAL, ORANGE, INK = "#187b76", "#df8b35", "#17363c"
COUNT_FORMAT = FuncFormatter(lambda x, _: f"{x:,.0f}")


def style_axis(ax):
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#c8d3d6")
    ax.grid(axis="x", color="#e3eaec", linewidth=0.7)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0, pad=8)
    ax.xaxis.set_major_formatter(COUNT_FORMAT)
    ax.set_xlabel("Recorded trips", labelpad=12, color=INK)


def save(fig, path):
    fig.savefig(path, dpi=180, facecolor="white", bbox_inches="tight")
    plt.close(fig)


def export_static_figures(result, features, destination):
    from .project_analysis import FIGURE_NAMES
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK,
                         "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK})
    tables, summary = result.tables, result.summary
    totals = tables["09_zone_totals"]
    zones = gpd.GeoDataFrame.from_features(features, crs=4326).merge(totals, on="zone_id", validate="one_to_one").to_crs(2263)
    maximum = int(totals[["pickup_trips", "dropoff_trips"]].max().max())
    cmap = LinearSegmentedColormap.from_list("taxi_activity", ["#edf1f3", "#c6e5dd", "#479e90", "#083d51"])
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 6.8))
    for ax, field, title in zip(axes, ("pickup_trips", "dropoff_trips"), ("Pickup zones", "Drop-off zones")):
        zones.plot(column=field, ax=ax, cmap=cmap, vmin=0, vmax=maximum, edgecolor="#7e969e", linewidth=0.24)
        ax.set_title(title, fontsize=13, loc="left", pad=12, weight="bold")
        ax.set_axis_off()
    fig.suptitle("Where yellow taxi trips begin and end", fontsize=19, x=0.06, ha="left", weight="bold")
    fig.text(0.06, 0.92, f"May–June 2025 · {summary['spatial_cohort']:,} spatially eligible trips · one shared color scale", fontsize=10)
    fig.subplots_adjust(top=0.86, bottom=0.15, left=0.04, right=0.96, wspace=0.08)
    cax = fig.add_axes([0.28, 0.105, 0.45, 0.025])
    colorbar = fig.colorbar(plt.cm.ScalarMappable(norm=Normalize(0, maximum), cmap=cmap), cax=cax, orientation="horizontal", format=COUNT_FORMAT)
    colorbar.set_label("Recorded trips per zone · unequal zone areas", labelpad=7)
    save(fig, destination / f"{FIGURE_NAMES[0]}.png")

    top_ids = set(totals.nlargest(10, "pickup_trips")["zone_id"]) | set(totals.nlargest(10, "dropoff_trips")["zone_id"])
    top = totals.loc[totals["zone_id"].isin(top_ids)].copy()
    top["combined"] = top["pickup_trips"] + top["dropoff_trips"]
    top = top.sort_values(["combined", "zone_id"], ascending=[False, True])
    fig, ax = plt.subplots(figsize=(12.5, 7))
    y = np.arange(len(top))
    ax.barh(y - 0.19, top["pickup_trips"], height=0.35, color=TEAL, label="Pickups")
    ax.barh(y + 0.19, top["dropoff_trips"], height=0.35, color=ORANGE, label="Drop-offs")
    ax.set_yticks(y, top["Zone"])
    ax.invert_yaxis()
    style_axis(ax)
    ax.set_title("Busiest origin and destination zones", fontsize=18, loc="left", pad=45, weight="bold")
    ax.text(0, 1.035, "Union of both top tens · ordered by combined endpoint counts · May–June 2025", transform=ax.transAxes)
    ax.legend(frameon=False, loc="lower right")
    fig.subplots_adjust(left=0.25, right=0.96, bottom=0.12, top=0.83)
    save(fig, destination / f"{FIGURE_NAMES[1]}.png")

    routes = tables["09_directed_routes"].head(10)
    fig, ax = plt.subplots(figsize=(13, 6.5))
    ax.barh(np.arange(len(routes)), routes["trips"], color=TEAL, height=0.63)
    ax.set_yticks(np.arange(len(routes)), routes["pickup_zone"] + " → " + routes["dropoff_zone"])
    ax.invert_yaxis()
    for i, trips in enumerate(routes["trips"]):
        ax.text(trips + routes["trips"].max() * 0.015, i, f"{trips:,}", va="center", fontsize=10)
    ax.set_xlim(0, routes["trips"].max() * 1.18)
    style_axis(ax)
    ax.set_title("Ten busiest directed zone-to-zone routes", fontsize=18, loc="left", pad=45, weight="bold")
    ax.text(0, 1.045, "Different mapped zones · same-zone trips excluded · May–June 2025", transform=ax.transAxes)
    fig.subplots_adjust(left=0.49, right=0.97, top=0.82, bottom=0.13)
    save(fig, destination / f"{FIGURE_NAMES[2]}.png")

    matrix = tables["09_borough_flows"].set_index("pickup_borough")
    values = matrix.to_numpy(dtype=float)
    fig, ax = plt.subplots(figsize=(10.5, 8.5))
    image = ax.imshow(values, cmap="BuGn", vmin=0, vmax=values.max())
    ax.set_xticks(np.arange(len(matrix.columns)), matrix.columns, rotation=30, ha="right", rotation_mode="anchor")
    ax.set_yticks(np.arange(len(matrix)), matrix.index)
    for i in range(len(matrix)):
        for j in range(len(matrix.columns)):
            ax.text(j, i, f"{values[i,j]:,.0f}", ha="center", va="center", fontsize=8.5,
                    color="white" if values[i,j] > values.max() * 0.5 else INK)
    ax.set_xlabel("Drop-off borough or airport area", labelpad=15)
    ax.set_ylabel("Pickup borough or airport area", labelpad=12)
    ax.set_title("Borough-to-borough flows", fontsize=18, loc="left", pad=45, weight="bold")
    ax.text(0, 1.045, f"{summary['both_endpoints_mapped']:,} trips with two mapped endpoints · includes same-zone trips", transform=ax.transAxes)
    cbar = fig.colorbar(image, ax=ax, fraction=0.04, pad=0.04, format=COUNT_FORMAT)
    cbar.set_label("Recorded trips", labelpad=10)
    fig.subplots_adjust(top=0.82, bottom=0.18, left=0.19, right=0.9)
    save(fig, destination / f"{FIGURE_NAMES[3]}.png")
