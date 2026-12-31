"""Draw the pictures in docs/pictures from the walkthroughs' real data.

Run it in a folder where the walkthroughs have been run, so these files exist:
power.csv (electricity), people/*.csv (people) and match.npy (Counter-Strike).

    python scripts/make_doc_pictures.py <that folder>

match.npy is a pickle file, which can run code when opened. Only use the file named in the
Counter-Strike walkthrough. Needs matplotlib and Pillow.
"""
from __future__ import annotations

from collections import Counter
from pathlib import Path
import sys

import matplotlib

matplotlib.use("svg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw

from kuration import input

DATA = Path(sys.argv[1])
OUT = Path(__file__).parents[1] / "docs" / "pictures"
BLUE, GRAY, RED = "#257de0", "#9c9c9c", "#dc3c3d"
INK, SOFT, GRID, PAPER = "#191919", "#666666", "#e1e1e1", "#ffffff"
plt.rcParams.update({
    "font.family": "sans-serif", "font.size": 11, "text.color": INK, "axes.labelcolor": SOFT,
    "xtick.color": SOFT, "ytick.color": SOFT, "axes.edgecolor": GRID, "figure.facecolor": PAPER,
    "axes.facecolor": PAPER, "axes.spines.top": False, "axes.spines.right": False,
    "svg.hashsalt": "kuration", "axes.titlelocation": "left", "axes.titlesize": 12,
})


def save(figure, name):
    figure.savefig(OUT / name, bbox_inches="tight", metadata={"Date": None})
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
    axes.text(len(pool) + 8, 2.0, "limit: 2.0", va="center")
    axes.set(xlabel="Day", ylabel="Temperature spread (°C)", xlim=(-8, len(pool) + 5), ylim=(0, None))
    axes.legend(frameon=False, loc="lower left", bbox_to_anchor=(0, 1), ncols=2)
    save(figure, "electricity-limit.svg")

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
    save(figure, "electricity-mix.svg")


def people():
    pieces = (input(str(DATA / "people" / "*.csv"), time="timestamp", entity="sensor", hz=37)
              .window(2, unit="seconds").measure("motion", "std", of="z"))

    def chosen(**floor):
        result = (pieces.tag("activity", **floor).bin("motion", bins=6)
                  .sample("equal", n=100).collect())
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
            axes.text(value + 0.7, row, value if value else "0  lost", va="center",
                      color=INK if value else RED, fontweight="normal" if value else "bold")
        axes.set_title(title)
        axes.set_yticks(rows, [name.capitalize() for name in names])
        axes.spines["bottom"].set_visible(False)
        axes.tick_params(left=False, bottom=False, labelbottom=False)
    save(figure, "people-activities.svg")


def counter_strike():
    recording = np.load(DATA / "match.npy", allow_pickle=True)
    path = np.array([[info["localpos1"], info["localpos2"]] for info in recording[:, 1]])
    figure, axes = plt.subplots(figsize=(8, 4.2))
    first, last = 12 * 16, 16 * 16
    axes.plot(*path[:first + 1].T, color=BLUE, linewidth=2, label="Kept")
    axes.plot(*path[last - 1:992].T, color=BLUE, linewidth=2)
    axes.plot(*path[first:last].T, color=RED, linewidth=2, linestyle=(0, (4, 2)), label="Rejected")
    for index, words, offset in [(0, "start", (8, 4)), (199, "dies, 12.4 s", (8, -14)),
                                 (248, "comes back, 15.5 s", (8, 10)), (991, "end", (8, 4))]:
        axes.scatter(*path[index], s=45, color=INK, edgecolor=PAPER, linewidth=1.5, zorder=3)
        axes.annotate(words, path[index], xytext=offset, textcoords="offset points")
    axes.set_aspect("equal")
    axes.set(xlabel="Map position, x", ylabel="Map position, y")
    axes.legend(frameon=False, loc="lower left", bbox_to_anchor=(0, 1), ncols=2)
    save(figure, "counter-strike-path.svg")

    sheet = Image.new("RGB", (2 * 560 + 20, 300 + 30), PAPER)
    draw = ImageDraw.Draw(sheet)
    for column, (index, words) in enumerate([(27, "Before"), (28, "After: 1/16 second later")]):
        picture = Image.fromarray(recording[index, 0][:, :, ::-1].copy()).resize((560, 300))
        sheet.paste(picture, (column * 580, 30))
        draw.text((column * 580, 6), words, fill=INK, font_size=17)
    sheet.save(OUT / "counter-strike-mismatch.png", optimize=True)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    electricity()
    people()
    counter_strike()
