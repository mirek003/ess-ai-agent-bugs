"""Common matplotlib style for the paper figures (same colours in every figure)."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from common import RESULTS  # noqa: E402

AGENT = "#2a78d6"
HUMAN = "#eb6834"
GROUP_COLORS = {"agent": AGENT, "human": HUMAN}
INK = "#0b0b0b"
MUTED = "#52514e"
GRID = "#e4e3df"
FIGURES = RESULTS / "figures"
FIGURES.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9,
    "axes.edgecolor": MUTED,
    "axes.labelcolor": INK,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.color": GRID,
    "grid.linewidth": 0.6,
    "axes.axisbelow": True,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "legend.frameon": False,
    "figure.dpi": 200,
    "savefig.bbox": "tight",
})


def save(fig, name):
    path = FIGURES / f"{name}.png"
    fig.savefig(path)
    plt.close(fig)
    return path
