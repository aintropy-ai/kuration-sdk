"""Draw the pictures in docs/pictures from the walkthroughs' real data.

Run it in a folder where the walkthroughs have been run, so these files exist:
power.csv (electricity), people/*.csv (people) and match.npy (Counter-Strike).

    python scripts/make_doc_pictures.py <that folder>

match.npy is a pickle file, which can run code when opened. Only use the file named in the
Counter-Strike walkthrough. Needs matplotlib.
"""
from __future__ import annotations

from collections import Counter
from pathlib import Path
import sys

import matplotlib

matplotlib.use("svg")
import matplotlib.pyplot as plt
import numpy as np

from kuration import input

DATA = Path(sys.argv[1])
OUT = Path(__file__).parents[1] / "docs" / "pictures"
# AIntropy Design System colors: blue, gray, red, text, soft text, border, card.
THEMES = {
    "": ("#3a6eaf", "#7c8a99", "#d96a66", "#14202c", "#5a6b7d", "#d6dfea", "#ffffff"),
    "-dark": ("#5d9cec", "#667383", "#d96a66", "#edf2f8", "#8595a7", "#1f2a36", "#131c27"),
}


def use_theme(ending):
    """Draw what follows in one theme. Its files get this ending."""
    global ENDING, BLUE, GRAY, RED, INK, SOFT, GRID, PAPER
    ENDING = ending
    BLUE, GRAY, RED, INK, SOFT, GRID, PAPER = THEMES[ending]
    plt.rcParams.update({
        "font.family": ["Inter", "Helvetica Neue", "Arial", "DejaVu Sans"], "font.size": 11,
        "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT,
        "axes.edgecolor": GRID, "figure.facecolor": PAPER, "axes.facecolor": PAPER,
        "axes.spines.top": False, "axes.spines.right": False, "svg.hashsalt": "kuration",
        "axes.titlelocation": "left", "axes.titlesize": 12,
    })


def save(figure, name):
    figure.savefig(OUT / f"{name}{ENDING}.svg", bbox_inches="tight", pad_inches=0.25,
                    metadata={"Date": None})
    plt.close(figure)


def electricity():
    days = (input(str(DATA / "power.csv"), time="date", hz=1 / 3600).window(24)
            .measure("load", "mean", of="HUFL").measure("swing", "std", of="OT"))
    even = (days.filter("swing", ">=", 2.0).bin("load", bins=4).sample("equal", n=60).collect())
    pool = days.sample("top-k", n=1000, weights={"swing": 1.0}).collect().all_segments
    swing = np.array([day.features["swing"] for day in pool])
    load = np.array([day.features["load"] for day in pool])
    keep = swing >= 2.0

    figure, axes = plt.subplots(figsize=(8, 3.8))
    number = np.arange(1, len(pool) + 1)
    axes.scatter(number[~keep], swing[~keep], s=14, color=GRAY, label=f"Rejected ({(~keep).sum()})")
    axes.scatter(number[keep], swing[keep], s=14, color=BLUE, label=f"Kept ({keep.sum()})")
    axes.axhline(2.0, color=INK, linewidth=1.2)
    axes.text(len(pool) + 14, 2.0, "limit: 2.0", va="center")
    axes.set(xlabel="Day", ylabel="Temperature spread (°C)", xlim=(-8, len(pool) + 5), ylim=(0, None))
    axes.legend(frameon=False, loc="lower left", bbox_to_anchor=(0, 1), ncols=2)
    save(figure, "electricity-limit")

    edges = np.quantile(load, [0.25, 0.5, 0.75])
    before = np.bincount(np.digitize(load[keep], edges), minlength=4)
    after = np.bincount(np.digitize([day.features["load"] for day in even.selected], edges),
                        minlength=4)
    figure, both = plt.subplots(1, 2, figsize=(8, 3), sharey=True)
    for axes, counts, title, color in [
            (both[0], before, f"The {before.sum()} days that passed", GRAY),
            (both[1], after, f"The {after.sum()} days picked", BLUE)]:
        bars = axes.bar(["Lowest\nload", "Low", "High", "Highest\nload"], counts, 0.6, color=color)
        axes.bar_label(bars, padding=3, color=INK)
        axes.set_title(title)
        axes.spines["left"].set_visible(False)
        axes.tick_params(left=False, labelleft=False, bottom=False)
    save(figure, "electricity-mix")


def people():
    pieces = (input(str(DATA / "people" / "*.csv"), time="timestamp", entity="sensor", hz=37)
              .window(2, unit="seconds")
              .measure("motion", "std", of="z", scope="per_entity_mean"))

    def chosen(**floor):
        result = (pieces.tag("activity", **floor).bin("motion", bins=6)
                  .sample("equal", n=40).collect())
        count = lambda group: Counter(  # noqa: E731
            tag.removeprefix("activity:") for piece in group for tag in piece.tags)
        return count(result.all_segments), count(result.selected)

    pool, without = chosen()
    _, with_floor = chosen(min_frac=0.05)
    names = [name for name, _ in pool.most_common()][::-1]
    rows = np.arange(len(names))
    figure, both = plt.subplots(1, 2, figsize=(8.6, 4.4), sharey=True, sharex=True)
    for axes, counts, title in [(both[0], without, "No minimum"),
                                (both[1], with_floor, "At least 5% of each")]:
        values = [counts[name] for name in names]
        axes.barh(rows, values, 0.6, color=BLUE)
        for row, value in zip(rows, values, strict=True):
            axes.text(value + 0.3, row, value if value else "0  lost", va="center")
        axes.set_title(title)
        axes.set_yticks(rows, [name.capitalize() for name in names])
        axes.spines["bottom"].set_visible(False)
        axes.tick_params(left=False, bottom=False, labelbottom=False)
    save(figure, "people-activities")


def counter_strike():
    recording = np.load(DATA / "match.npy", allow_pickle=True)
    path = np.array([[info["localpos1"], info["localpos2"]] for info in recording[:, 1]])
    figure, axes = plt.subplots(figsize=(8, 4.2))
    first, last = 12 * 16, 16 * 16
    axes.plot(*path[:first + 1].T, color=BLUE, linewidth=2, label="Kept")
    axes.plot(*path[last - 1:992].T, color=BLUE, linewidth=2)
    axes.plot(*path[first:last].T, color=RED, linewidth=2, linestyle=(0, (4, 2)), label="Rejected")
    for index, words, offset in [(0, "start", (8, 4)), (200, "dies, 12.5 s", (10, -16)),
                                 (248, "comes back, 15.5 s", (8, 10)), (991, "end", (-6, -18))]:
        axes.scatter(*path[index], s=45, color=INK, edgecolor=PAPER, linewidth=1.5, zorder=3)
        axes.annotate(words, path[index], xytext=offset, textcoords="offset points")
    axes.set_aspect("equal")
    axes.set(xlabel="Map position, x", ylabel="Map position, y")
    axes.legend(frameon=False, loc="lower left", bbox_to_anchor=(0, 1), ncols=2)
    save(figure, "counter-strike-path")

    figure, both = plt.subplots(1, 2, figsize=(8, 2.9))
    for axes, title, start, end, color in [
            (both[0], "Expected: the picture moves down", 0.72, 0.28, BLUE),
            (both[1], "Measured: it moved up by 1 pixel", 0.28, 0.72, RED)]:
        axes.add_patch(plt.Rectangle((0.08, 0.06), 0.84, 0.88, fill=False, edgecolor=GRAY,
                                     linewidth=1.5))
        axes.annotate("", xy=(0.5, end), xytext=(0.5, start),
                      arrowprops={"arrowstyle": "-|>", "color": color, "linewidth": 3,
                                  "mutation_scale": 26})
        axes.set(xlim=(0, 1), ylim=(0, 1), title=title)
        axes.axis("off")
    save(figure, "counter-strike-mismatch")


def conversion():
    figure, axes = plt.subplots(figsize=(8, 3.6))
    box = {"boxstyle": "round,pad=0.45", "facecolor": PAPER, "edgecolor": GRAY}
    names = ["CSV", "JSON", "JSON Lines", "Parquet", "NPZ", "HDF5"]
    for name, height in zip(names, np.linspace(0.93, 0.07, len(names)), strict=True):
        axes.text(0.1, height, name, ha="center", va="center", bbox=box)
        axes.annotate("", xy=(0.4, 0.5 + (height - 0.5) * 0.3), xytext=(0.2, height),
                      arrowprops={"arrowstyle": "-|>", "color": GRAY})
    axes.text(0.49, 0.5, "Kuration", ha="center", va="center", color="#ffffff" if ENDING == "" else "#0a1017",
              bbox={"boxstyle": "round,pad=1.1", "facecolor": BLUE, "edgecolor": BLUE})
    axes.annotate("", xy=(0.68, 0.5), xytext=(0.59, 0.5),
                  arrowprops={"arrowstyle": "-|>", "color": GRAY})
    rows = [("HUFL", "5.8, 5.7, 5.2, ..."), ("OT", "30.5, 27.8, 27.8, ..."),
            ("_present", "yes, yes, yes, ...")]
    axes.text(0.7, 0.8, "The same layout every time")
    for (name, values), height in zip(rows, [0.62, 0.48, 0.34], strict=True):
        axes.text(0.7, height, name)
        axes.text(0.82, height, values, color=SOFT)
    axes.text(0.7, 0.18, "The date column is removed")
    axes.set(xlim=(0, 1.06), ylim=(0, 1))
    axes.axis("off")
    save(figure, "conversion")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for theme in THEMES:
        use_theme(theme)
        conversion()
        electricity()
        people()
        counter_strike()
