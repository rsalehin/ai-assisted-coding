"""Write the two loop diagrams to figures/ as PNG (for slides) and SVG."""

import pathlib

import matplotlib

matplotlib.use("Agg")
from loops import tdd_loop, workflow_loop  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parents[1] / "figures"
OUT.mkdir(exist_ok=True)
for name, draw in (("workflow-loop", workflow_loop), ("tdd-loop", tdd_loop)):
    fig = draw()
    for ext in ("png", "svg"):
        fig.savefig(OUT / f"{name}.{ext}", dpi=200, bbox_inches="tight",
                    facecolor="white")
    print(OUT / f"{name}.png")
