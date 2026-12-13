"""The two loop diagrams of the workshop, drawn with matplotlib.

workflow_loop(): the five steps as a cycle, with the TDD loop inside
                 Step 3 and the way back from Step 4 to Step 2.
tdd_loop():      red, green, refactor, and "break the code" beside it.

python tools/make_figures.py writes both as PNG and SVG to figures/.
The notebook contains a copy of this file, so it runs on its own.
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

NAVY, OCHRE, PAPER = "#043882", "#8A6D2F", "#FAF8F3"
TEXT, MUTED, RULE = "#222222", "#6B675E", "#DDD6C6"
RED, GREEN = "#A12C2C", "#2E6B4A"


def _box(ax, xy, w, h, title, body, edge):
    """A rounded box centred at xy, with a bold title and a smaller body."""
    x, y = xy
    ax.add_patch(FancyBboxPatch(
        (x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.05",
        facecolor="white", edgecolor=edge, linewidth=2))
    ax.text(x, y + h * 0.25, title, ha="center", va="center", fontsize=11.5,
            fontweight="bold", color=edge)
    ax.text(x, y - h * 0.15, body, ha="center", va="center", fontsize=9,
            color=TEXT, linespacing=1.3)


def _arrow(ax, a, b, color=MUTED, rad=0.0, style="-|>", ls="-", lw=1.8):
    """An arrow from point a to point b, curved by rad."""
    ax.add_patch(FancyArrowPatch(
        a, b, arrowstyle=style, mutation_scale=16, color=color, lw=lw,
        linestyle=ls, connectionstyle=f"arc3,rad={rad}"))


def _edge(c1, c2, w, h, gap=0.12):
    """Point where the line from box centre c1 towards c2 leaves the box."""
    c1, c2 = np.asarray(c1, float), np.asarray(c2, float)
    d = c2 - c1
    t = min((w / 2 + gap) / abs(d[0]) if d[0] else np.inf,
            (h / 2 + gap) / abs(d[1]) if d[1] else np.inf)
    return c1 + t * d


def workflow_loop(ax=None):
    """The five steps as a cycle; returns the figure."""
    if ax is None:
        fig, ax = plt.subplots(figsize=(9.5, 6.4))
    fig = ax.figure
    ax.set_xlim(-5.6, 5.6)
    ax.set_ylim(-3.4, 3.6)
    ax.set_aspect("equal")
    ax.axis("off")
    steps = [
        ((0.0, 2.65), "1  Assumptions first",
         "the model lists what it\nwould assume; no code yet", NAVY),
        ((3.75, 0.55), "2  Specify, then test",
         "answer every assumption;\ntests first: they fail (red)", NAVY),
        ((2.35, -2.35), "3  Small pieces to green",
         "red, green, refactor;\none function at a time", OCHRE),
        ((-2.35, -2.35), "4  Check independently",
         "test the tests: break\nthe code on purpose", NAVY),
        ((-3.75, 0.55), "5  Keep the conventions",
         "AGENTS.md, read at\nevery session start", NAVY),
    ]
    w, h = 3.1, 1.2
    for p, title, body, edge in steps:
        _box(ax, p, w, h, title, body, edge)
    pos = [s[0] for s in steps]
    for i in range(5):
        a, b = pos[i], pos[(i + 1) % 5]
        _arrow(ax, _edge(a, b, w, h), _edge(b, a, w, h), color=NAVY,
               rad=-0.15)
    # dashed way back: a check exposes a gap in the specification
    _arrow(ax, _edge(pos[3], pos[1], w, h), _edge(pos[1], pos[3], w, h),
           color=RED, rad=0.12, ls="--")
    ax.text(0.15, -0.35, "a check exposes a gap:\nback to the specification",
            ha="center", va="center", fontsize=9, color=RED, style="italic")
    ax.text(0.0, 0.95, "repeat for every piece", ha="center", va="center",
            fontsize=9.5, color=MUTED)
    return fig


def tdd_loop(ax=None):
    """Red, green, refactor, with 'break the code' beside it."""
    if ax is None:
        fig, ax = plt.subplots(figsize=(9, 5.2))
    fig = ax.figure
    ax.set_xlim(-4.6, 6.4)
    ax.set_ylim(-3.0, 3.2)
    ax.set_aspect("equal")
    ax.axis("off")
    nodes = [
        ((0.0, 2.0), "RED", "write the tests first;\nrun them: they fail", RED),
        ((2.3, -1.5), "GREEN",
         "generate the code until\nthe tests pass, unchanged", GREEN),
        ((-2.3, -1.5), "REFACTOR",
         "tidy names and structure;\nthe tests stay green", NAVY),
    ]
    w, h = 3.2, 1.35
    for p, t, b, c in nodes:
        _box(ax, p, w, h, t, b, c)
    pts = [np.array(p) for p, *_ in nodes]
    for i in range(3):
        a, b = pts[i], pts[(i + 1) % 3]
        d = (b - a) / np.linalg.norm(b - a)
        _arrow(ax, a + d * 1.25, b - d * 1.25, color=MUTED, rad=-0.25)
    ax.text(0, -0.05, "one small piece\nper loop", ha="center", va="center",
            fontsize=10, color=MUTED)
    ax.text(-2.75, 1.05, "next piece", ha="center", fontsize=9, color=MUTED,
            style="italic")
    # beside the loop: break the code (Step 4)
    _box(ax, (5.0, 0.2), 2.6, 1.6, "BREAK THE CODE",
         "flip a sign on purpose:\nat least one test\nmust fail (Step 4)", OCHRE)
    _arrow(ax, (3.6, -1.0), (3.75, -0.3), color=OCHRE, rad=0.2, ls="--")
    return fig


if __name__ == "__main__":
    workflow_loop()
    tdd_loop()
    plt.show()
