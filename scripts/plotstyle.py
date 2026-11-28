"""Shared figure style: validated categorical palette (dataviz reference instance, light mode),
thin marks, recessive grid, one y-axis per chart, legend for >= 2 series."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

CAT = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]
MARKERS = ["o", "s", "^", "D", "v", "P"]   # secondary encoding: identity is never colour alone
TEXT, GRID = "#1f1f1f", "#d9d9d9"


def setup():
    plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#8a8a8a", "axes.labelcolor": TEXT,
                         "xtick.color": TEXT, "ytick.color": TEXT, "axes.grid": True, "grid.color": GRID,
                         "grid.linewidth": .6, "axes.spines.top": False, "axes.spines.right": False,
                         "lines.linewidth": 2, "lines.markersize": 5, "legend.frameon": False,
                         "figure.dpi": 150, "savefig.bbox": "tight"})
