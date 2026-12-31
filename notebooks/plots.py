"""Shared plotting helpers, so every notebook draws the same kinds of figure in the same style."""
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

COLOURS = ["#3F63C4", "#D9691E", "#159A82", "#B03060"]
INK, MUTED, GRID = "#343A40", "#6B6B6B", "#E3E1DC"
DIVERGING = LinearSegmentedColormap.from_list("blue_grey_orange", ["#B5520F", "#F0B48C", "#F1F0EE", "#9FB3E6", "#2B4BA0"])

plt.rcParams.update({
    "figure.dpi": 110, "savefig.dpi": 160, "font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": INK,
    "text.color": INK, "xtick.color": MUTED, "ytick.color": MUTED, "axes.titlesize": 11, "axes.titlelocation": "left",
    "axes.spines.top": False, "axes.spines.right": False, "lines.linewidth": 2, "lines.markersize": 6,
})


def heatmap(ax, values, rows, cols, title="", limit=None, fmt="{:.2f}", row_label="Layer", fontsize=8):
    """Diverging heatmap centred on zero (blue positive, orange negative), with the value in every cell."""
    values = values.detach().cpu().numpy() if hasattr(values, "detach") else values
    limit = limit or abs(values).max()
    image = ax.imshow(values, cmap=DIVERGING, vmin=-limit, vmax=limit, aspect="auto")
    ax.set_xticks(range(len(cols)), cols)
    ax.set_yticks(range(len(rows)), rows)
    ax.set_ylabel(row_label)
    ax.set_title(title)
    ax.tick_params(length=0)
    ax.spines[:].set_visible(False)
    for i in range(values.shape[0]):
        for j in range(values.shape[1]):
            strong = abs(values[i, j]) > 0.62 * limit
            ax.text(j, i, fmt.format(values[i, j]), ha="center", va="center", fontsize=fontsize,
                    color="white" if strong else INK)
    return image


def lines(ax, x, series, xlabel="", ylabel="", title="", zero=False, chance=None, order=None):
    """One line per entry of ``series`` ({label: values}). ``order`` fixes which label gets which colour."""
    markers = ["o", "s", "^", "D"]
    for label, y in series.items():
        i = (order or list(series)).index(label)
        ax.plot(x, y, color=COLOURS[i], marker=markers[i], markeredgecolor="white", label=label)
    ax.grid(axis="y", color=GRID, linewidth=1)
    ax.set_axisbelow(True)
    if zero:
        ax.axhline(0, color=MUTED, linewidth=1)
    if chance is not None:
        ax.axhline(chance, color=MUTED, linewidth=1.5, linestyle=(0, (6, 4)))
        ax.annotate("chance", (0.99, chance), xycoords=("axes fraction", "data"), ha="right", va="bottom", fontsize=8, color=MUTED)
    ax.set(xlabel=xlabel, ylabel=ylabel, title=title)
    if len(series) > 1:
        ax.legend(frameon=False, fontsize=9)
