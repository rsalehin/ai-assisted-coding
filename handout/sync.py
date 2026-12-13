"""Copy code, program output and figures into handout/ before compiling.

The handout contains no pasted code: every listing and every number is
taken from the repository by this script. Run from the repository root:

    python handout/sync.py && cd handout && latexmk handout.tex
"""

import ast
import difflib
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "handout" / "code"
STUB = (
    "import astropy.units as u\n\nNU0 = 1.0 * u.GHz\n\n\n"
    "def fit_spectral_index(freq, flux, flux_err, nu0=NU0):\n"
    "    raise NotImplementedError  # not written yet\n"
)


def body(rel):
    """A Python file without its module docstring."""
    text = (ROOT / rel).read_text()
    m = re.match(r'\s*""".*?"""\n+', text, re.S)
    return text[m.end():] if m else text


def pytest_with(module_text, path="tests", tb="no"):
    """Run the tests against a given version of spectral_index.py."""
    with tempfile.TemporaryDirectory() as tmp:
        work = pathlib.Path(tmp)
        for name in ("spectral", "tests", "counterexamples"):
            shutil.copytree(ROOT / name, work / name)
        shutil.copy(ROOT / "pytest.ini", work)
        (work / "spectral" / "spectral_index.py").write_text(module_text)
        res = subprocess.run(
            [sys.executable, "-m", "pytest", "-q", f"--tb={tb}", "-rf",
             "-p", "no:cacheprovider", path],
            cwd=work, capture_output=True, text=True, check=False,
            env={**__import__("os").environ, "COLUMNS": "200"})
    lines = [ln for ln in res.stdout.splitlines()
             if ln.startswith("FAILED") or " passed" in ln or " failed" in ln]
    lines = [re.sub(r" in [0-9.]+s$", "", ln) for ln in lines]
    lines = [re.sub(r"np\.float64\(([0-9.]+)\)",
                    lambda m: f"{float(m.group(1)):.2f}", ln) for ln in lines]
    lines = [ln.replace(" - NotImplementedError", "") for ln in lines]
    return "\n".join(ln.replace("tests/test_spectral_index.py::", "")
                     for ln in lines) + "\n"


def excerpt(rel, names):
    """The named top-level functions of a file, with their decorators."""
    src = (ROOT / rel).read_text()
    lines = src.splitlines()
    parts = []
    for node in ast.parse(src).body:
        if isinstance(node, ast.FunctionDef) and node.name in names:
            start = min([node.lineno] + [d.lineno for d in node.decorator_list])
            parts.append("\n".join(lines[start - 1:node.end_lineno]))
    return "\n\n\n".join(parts) + "\n"


if OUT.exists():
    shutil.rmtree(OUT)
(OUT / "outputs").mkdir(parents=True)
(OUT / "excerpts").mkdir(parents=True)

# files shown whole
for rel in ("answers/0-vague-answer.py", "answers/3c-refactored.py",
            "counterexamples/test_tautological.py", "AGENTS.md",
            ".github/workflows/tests.yml"):
    dst = OUT / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(ROOT / rel, dst)

# excerpts
(OUT / "excerpts" / "tests_known.py").write_text(excerpt(
    "tests/test_spectral_index.py",
    {"test_hand_calculation_two_points",
     "test_noise_free_simulation_both_signs"}))
(OUT / "excerpts" / "tests_stat.py").write_text(excerpt(
    "tests/test_spectral_index.py",
    {"test_reported_uncertainty_matches_scatter"}))
(OUT / "excerpts" / "stub.py").write_text(STUB)

# the fix as a diff: first answer -> corrected answer
diff = difflib.unified_diff(
    body("answers/3a-first-answer.py").splitlines(),
    body("answers/3b-corrected-answer.py").splitlines(),
    "a/spectral/spectral_index.py", "b/spectral/spectral_index.py",
    n=2, lineterm="")
(OUT / "outputs" / "fix_diff.txt").write_text("\n".join(diff) + "\n")

# test runs at each stage
stages = {
    "red": STUB,
    "first": body("answers/3a-first-answer.py"),
    "green": body("answers/3b-corrected-answer.py"),
    "refactor": body("answers/3c-refactored.py"),
}
for name, text in stages.items():
    (OUT / "outputs" / f"{name}.txt").write_text(pytest_with(text))

# scripts
vague = subprocess.run(
    [sys.executable, "-c",
     "import numpy as np, astropy.units as u\n"
     "from spectral.simulate import FREQ, simulate_spectrum\n"
     + body("answers/0-vague-answer.py") +
     "\nflux, err = simulate_spectrum(-0.7, 100 * u.mJy,"
     " np.random.default_rng(1))\n"
     "a = spectral_index(FREQ.to_value(u.GHz), flux.to_value(u.mJy))\n"
     "print('true alpha:    -0.700')\n"
     "print(f'vague answer:  {a:+.3f}   (no uncertainty)')\n"],
    cwd=ROOT, capture_output=True, text=True, check=True)
(OUT / "outputs" / "vague.txt").write_text(vague.stdout)
brk = subprocess.run([sys.executable, "tools/break_the_code.py"], cwd=ROOT,
                     capture_output=True, text=True, check=True)
(OUT / "outputs" / "break.txt").write_text(brk.stdout)

# figures
fig = ROOT / "handout" / "figures"
fig.mkdir(exist_ok=True)
subprocess.run([sys.executable, "tools/make_figures.py"], cwd=ROOT,
               check=True, capture_output=True)
for png in ("workflow-loop.png", "tdd-loop.png"):
    shutil.copy(ROOT / "figures" / png, fig / png)
env = {"PYTHONPATH": str(ROOT), "MPLBACKEND": "Agg", "PATH": "/usr/bin:/bin"}
for name in ("6-figure-vague", "6-figure-specified"):
    res = subprocess.run([sys.executable, str(ROOT / "answers" / f"{name}.py")],
                         cwd=fig, capture_output=True, text=True, env=env,
                         check=True)
    if res.stdout:
        (OUT / "outputs" / "figure.txt").write_text(res.stdout)
print("synced: listings, outputs and figures in handout/")
