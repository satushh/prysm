#!/usr/bin/env python3
"""Draws the bar chart of the post about the devnet model: how much less time a small node and a supernode need to
hold a verified aggregate under each change, against WOOF announce and pull with one request per peer and no
announce cap (arm A: EIP-8529 before the commit that adds ANNOUNCE_PEERS).

    levers_figure.py <dir> <figure.png> [<dir of the runs with 8 peers per node>]

<dir> is the output of analyze_devnet.py --full at 20 nodes: the chart needs its coverage.csv, the pairs of every
run, to take the median of an arm over all its runs. With the third argument the note under the chart says what
the same changes give a small node where each node has 8 peers.
"""

import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyze  # noqa: E402  The percentile and the colours of the figures.

BASE = "A"
# The changes, in the order of what they give a small node: arm, label.
LEVERS = [
    ("A-w64", "64 requests per peer, not 1"),
    ("B32-w4", "Erasure coding and 4 requests per peer"),
    ("A-w8", "8 requests per peer"),
    ("B32-a2", "Erasure coding and the announce cap"),
    ("B32", "Erasure coding"),
    ("A-w4", "4 requests per peer"),
    ("A-a2", "Announce cap, 2 of 19 peers per round"),
    ("A-a6", "Announce cap as written, 6 per round"),
]
SERIES = [("small", "Small nodes", analyze.FIGURE_COLORS["plain"]), ("super", "Supernodes", analyze.FIGURE_COLORS["coded"])]


def medians(source):
    """Returns the median time to hold per (arm, node class) over every run of the arm, and the runs of each arm."""
    held, runs = {}, {}
    with open(os.path.join(source, "coverage.csv")) as f:
        for r in csv.DictReader(f):
            runs.setdefault(r["arm"], set()).add(r["run"])
            if r["first_verified_ms"] != "":
                held.setdefault((r["arm"], r["node_class"]), []).append(float(r["first_verified_ms"]))
    return {k: analyze.percentile(v, 50) for k, v in held.items()}, runs


def main():
    source, dest = sys.argv[1], sys.argv[2]
    median, runs = medians(source)
    levers = [(arm, label) for arm, label in LEVERS if (arm, "small") in median]
    note = "Every node is a peer of the publisher here, which is true of two nodes in five on a devnet."
    if len(sys.argv) > 3:
        sparse, _ = medians(sys.argv[3])
        gains = [f"{100.0 * (sparse[(BASE, 'small')] - sparse[(arm, 'small')]) / sparse[(BASE, 'small')]:.0f}%"
                 for arm in ("A-w64", "B32-w4", "B32") if (arm, "small") in sparse]
        if len(gains) == 3:
            note = ("Where each node has 8 peers, so that two nodes in five are peers of the publisher as on a devnet, a small node needs "
                    f"{gains[0]}, {gains[1]} and {gains[2]} less in rows 1, 2 and 5.")

    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch

    ink, ink2, grid, axis = analyze.INK, analyze.INK_SECONDARY, analyze.GRID, analyze.AXIS
    plt.rcParams.update({"font.family": ["Helvetica Neue", "Arial", "DejaVu Sans"], "font.size": 10, "text.color": ink,
                         "axes.labelcolor": ink2, "xtick.color": ink2, "ytick.color": ink})

    fig, ax = plt.subplots(figsize=(10.4, 1.9 + 0.62 * len(levers)))
    height = 0.34
    for i, (arm, _) in enumerate(levers):
        for j, (cls, _, color) in enumerate(SERIES):
            gain = 100.0 * (median[(BASE, cls)] - median[(arm, cls)]) / median[(BASE, cls)]
            y = i + (j - 0.5) * (height + 0.035)
            ax.barh(y, gain, height=height, color=color, edgecolor="white", linewidth=0, zorder=3)
            text = f"{gain:.0f}% less" if gain >= 0 else f"{-gain:.0f}% more"
            ax.text(gain + (1.2 if gain >= 0 else -1.2), y, text, va="center", ha="left" if gain >= 0 else "right", fontsize=9.3, color=ink, zorder=4)

    ax.set_yticks(range(len(levers)))
    ax.set_yticklabels([f"{label}\n{len(runs[arm])} run{'s' if len(runs[arm]) > 1 else ''}" for arm, label in levers], fontsize=10, linespacing=1.35)
    for tick, (arm, label) in zip(ax.get_yticklabels(), levers):
        tick.set_color(ink)
    ax.invert_yaxis()
    ax.set_xlim(-30, 88)  # Room for the label of a bar that points left.
    ax.set_xticks([0, 25, 50, 75])
    ax.set_xticklabels(["0", "25%", "50%", "75%"])
    ax.axvline(0, color=axis, linewidth=1, zorder=2)
    ax.grid(True, axis="x", color=grid, linewidth=1, zorder=0)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left", "bottom"):
        ax.spines[side].set_visible(False)
    ax.tick_params(length=0)
    ax.set_xlabel("Less time for a node to hold a verified aggregate, median")

    legend = ax.legend([Patch(facecolor=color) for _, _, color in SERIES], [name for _, name, _ in SERIES], loc="lower right",
                       frameon=False, fontsize=9.5, labelcolor=ink, handlelength=1.1, handleheight=0.9, borderaxespad=0.4)
    legend.set_zorder(5)

    fig.subplots_adjust(left=0.31, right=0.985, top=1 - 1.05 / fig.get_figheight(), bottom=1.25 / fig.get_figheight())
    fig.suptitle("What each change gives a small node and a supernode", x=0.012, y=1 - 0.2 / fig.get_figheight(), ha="left", va="top", fontsize=13, fontweight="bold", color=ink)
    fig.text(0.012, 1 - 0.55 / fig.get_figheight(),
             "Change of the median time to hold a verified aggregate, against WOOF announce and pull with one request per peer and no announce cap.",
             ha="left", va="top", fontsize=9.5, color=ink2)
    fig.text(0.012, 0.03,
             f"A model of the PQ devnets: 20 Prysm nodes, each linked to the 19 others, shaped as the devnets are, 16 committees per slot. {len(runs[BASE])} runs of 32 slots of the baseline.\n"
             + note,
             ha="left", va="bottom", fontsize=8.5, color=ink2, linespacing=1.5)
    fig.savefig(dest, dpi=170, facecolor="white")
    print(dest)


if __name__ == "__main__":
    main()
