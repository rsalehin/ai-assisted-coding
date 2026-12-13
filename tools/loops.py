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
    """The workflow as two nested loops; returns the figure.

    Outer loop (specification, SDD): specify -> pieces -> check, and back
    to the specification when a check exposes a gap. Inner loop (TDD):
    red -> green -> refactor inside Step 3; it changes only the code.
    """
    if ax is None:
        fig, ax = plt.subplots(figsize=(11, 6.6))
    fig = ax.figure
    ax.set_xlim(-9.4, 7.0)
    ax.set_ylim(-3.7, 4.1)
    ax.set_aspect("equal")
    ax.axis("off")
    w, h = 4.1, 1.35
    p1, p2, p4, p5 = (-6.5, 2.55), (-1.55, 2.55), (-1.55, -2.25), (-6.5, -2.25)
    _box(ax, p1, w, h, "1  Assumptions first", "the model lists what it\nwould assume; no code yet", NAVY)
    _box(ax, p2, w, h, "2  Specify, then test", "the specification is the source\nof truth; tests first: red", NAVY)
    _box(ax, p4, w, h, "4  Check independently", "test the tests; compare with\nsomething outside the code", NAVY)
    _box(ax, p5, w, h, "5  Keep the conventions", "AGENTS.md or chat project;\nprompts/ under Git", NAVY)
    # Step 3: a large box with the inner TDD loop
    c3, w3, h3 = (3.85, 0.15), 5.6, 4.3
    ax.add_patch(FancyBboxPatch((c3[0] - w3 / 2, c3[1] - h3 / 2), w3, h3,
                 boxstyle="round,pad=0.02,rounding_size=0.08", facecolor=PAPER,
                 edgecolor=OCHRE, linewidth=2))
    ax.text(c3[0], c3[1] + h3 / 2 - 0.35, "3  Small pieces, each to green",
            ha="center", va="center", fontsize=11.5, fontweight="bold", color=OCHRE)
    ax.text(c3[0], c3[1] + h3 / 2 - 0.75, "inner loop (TDD): changes only the code",
            ha="center", va="center", fontsize=9, color=MUTED, style="italic")
    tri = {"RED": ((3.85, 1.05), RED), "GREEN": ((5.25, -1.0), GREEN),
           "REFACTOR": ((2.45, -1.0), NAVY)}
    for name, (p, col) in tri.items():
        ax.add_patch(FancyBboxPatch((p[0] - 0.75, p[1] - 0.28), 1.5, 0.56,
                     boxstyle="round,pad=0.02,rounding_size=0.05",
                     facecolor="white", edgecolor=col, linewidth=1.6))
        ax.text(p[0], p[1], name, ha="center", va="center", fontsize=9.5,
                fontweight="bold", color=col)
    pts = [tri[k][0] for k in ("RED", "GREEN", "REFACTOR")]
    for i in range(3):
        a, b = pts[i], pts[(i + 1) % 3]
        _arrow(ax, _edge(a, b, 1.5, 0.56, 0.08), _edge(b, a, 1.5, 0.56, 0.08),
               color=MUTED, rad=-0.3, lw=1.4)
    ax.text(3.85, -0.25, "one piece\nper loop", ha="center", va="center",
            fontsize=8.5, color=MUTED)
    # outer loop arrows
    ax.annotate("", xy=(p1[0] - w / 2 - 0.05, p1[1] + 0.35), xytext=(-9.3, p1[1] + 1.05),
                arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1.6))
    ax.text(-9.3, p1[1] + 1.25, "a request", fontsize=9, color=MUTED)
    _arrow(ax, _edge(p1, p2, w, h), _edge(p2, p1, w, h), color=NAVY)
    _arrow(ax, (p2[0] + w / 2 + 0.12, p2[1]), (c3[0] - 0.6, c3[1] + h3 / 2 + 0.1),
           color=NAVY, rad=-0.25)
    _arrow(ax, (c3[0] - 0.6, c3[1] - h3 / 2 - 0.1), (p4[0] + w / 2 + 0.12, p4[1]),
           color=NAVY, rad=-0.25)
    _arrow(ax, (p4[0], p4[1] + h / 2 + 0.12), (p2[0], p2[1] - h / 2 - 0.12),
           color=RED, ls="--")
    ax.text(-1.75, 0.15, "outer loop (spec-driven):\na check exposes a gap:\nspecification first, then\ntests, then code",
            ha="right", va="center", fontsize=9, color=RED, style="italic")
    _arrow(ax, _edge(p4, p5, w, h), _edge(p5, p4, w, h), color=NAVY)
    ax.text(-4.03, -3.25, "all checks pass", ha="center", fontsize=8.5, color=MUTED)
    _arrow(ax, (p5[0], p5[1] + h / 2 + 0.12), (p1[0], p1[1] - h / 2 - 0.12),
           color=MUTED, ls=":")
    ax.text(-6.35, 0.15, "next task", ha="left", va="center", fontsize=9,
            color=MUTED, style="italic")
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
