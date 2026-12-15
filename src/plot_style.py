"""Shared matplotlib style for all figures in the project.

Colours follow a validated colour-blind-safe categorical order; sequential and
diverging maps use one blue ramp and a blue <-> grey <-> red pair.
"""
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import pandas as pd

# Categorical slots, used in this fixed order (never cycled).
BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN, VIOLET, RED = (
    "#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647",
)
SERIES = [BLUE, ORANGE, AQUA, YELLOW, MAGENTA, GREEN, VIOLET, RED]

INK = "#191919"
INK_2 = "#666666"
GRID = "#e7e7e7"
AXIS = "#c2c2c2"
MUTED = "#b5b5b5"          # context series (shown behind a highlighted one)
NEUTRAL = "#efefef"        # diverging midpoint / period shading

# Diverging pair for changes: decrease = blue, increase = red, no change = grey.
DECREASE, INCREASE = "#1b64be", "#dc3c3d"
DIVERGING = LinearSegmentedColormap.from_list(
    "blue_grey_red", ["#0e3d7e", "#519ced", NEUTRAL, "#f18a59", "#b52b2c"]
)
SEQUENTIAL = LinearSegmentedColormap.from_list(
    "blues", ["#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"]
)

PERIODS = {
    "Pre-COVID (2017-19)": ("2017-01-01", "2019-12-31"),
    "COVID (2020-21)": ("2020-01-01", "2021-12-31"),
    "Post-COVID (2022-24)": ("2022-01-01", "2024-12-31"),
}
PERIOD_COLORS = {
    "Pre-COVID (2017-19)": BLUE,
    "COVID (2020-21)": ORANGE,
    "Post-COVID (2022-24)": AQUA,
}

FIG_DIR = Path("..") / "exports" / "figures"


def apply_style() -> None:
    mpl.rcParams.update({
        "figure.dpi": 110,
        "savefig.dpi": 200,
        "savefig.bbox": "tight",
        "font.family": "sans-serif",
        "font.size": 10,
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.labelsize": 10,
        "axes.labelcolor": INK_2,
        "axes.edgecolor": AXIS,
        "axes.linewidth": 0.8,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.grid.axis": "y",
        "axes.axisbelow": True,
        "grid.color": GRID,
        "grid.linewidth": 0.6,
        "xtick.color": INK_2,
        "ytick.color": INK_2,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
        "text.color": INK,
        "legend.frameon": False,
        "legend.fontsize": 9,
        "lines.linewidth": 2,
        "axes.prop_cycle": mpl.cycler(color=SERIES),
    })


def shade_covid(ax, label=True):
    """Grey band over the COVID period (2020-2021)."""
    ax.axvspan(pd.Timestamp("2020-01-01"), pd.Timestamp("2021-12-31"),
               color=NEUTRAL, zorder=0, label="COVID period (2020–21)" if label else None)


def thousands(ax, axis="y"):
    fmt = mpl.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}")
    (ax.yaxis if axis == "y" else ax.xaxis).set_major_formatter(fmt)


def save(fig, name: str) -> Path:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    path = FIG_DIR / f"{name}.png"
    fig.savefig(path)
    return path
