"""Build workshop.ipynb from the files in prompts/, answers/ and tools/.

The notebook is generated so that it always shows the same prompts and
answers as the repository. Run from the repository root:

    python tools/build_notebook.py            # writes workshop.ipynb
    python tools/build_notebook.py --execute  # and runs it (needs Jupyter)
"""

import pathlib
import re
import sys

import nbformat
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

ROOT = pathlib.Path(__file__).resolve().parents[1]
cells = []


def md(text):
    cells.append(new_markdown_cell(text.strip()))


def code(text):
    cells.append(new_code_cell(text.strip()))


def read(rel):
    return (ROOT / rel).read_text().rstrip() + "\n"


def prompt(rel):
    """The first ```text block of a prompt file."""
    m = re.search(r"```text\n(.*?)```", read(rel), re.S)
    return m.group(1).rstrip()


def module_body(rel):
    """A Python file without its module docstring."""
    text = read(rel)
    m = re.match(r'\s*""".*?"""\n+', text, re.S)
    return text[m.end():] if m else text


def writefile(path, rel, docstring=True):
    body = read(rel) if docstring else module_body(rel)
    code(f"%%writefile {path}\n" + body)


def table_of(rel):
    """The markdown table of a file, without the heading lines."""
    lines = read(rel).splitlines()
    return "\n".join(ln for ln in lines if ln.startswith("|"))


SPEC = prompt("prompts/2a-specify.md")  # the template, shown in 4.1
SPEC_EXAMPLE = """Write a Python function fit_spectral_index(freq, flux, flux_err).

What it computes: the spectral index alpha of a radio source.
Convention: S = S0 * (nu / 1 GHz)**alpha, so steep spectra have alpha < 0.
Inputs:  freq, flux, flux_err: astropy Quantities, shape (n,);
         any frequency unit and any flux-density unit.
Outputs: alpha and its 1-sigma uncertainty (floats); S0 at 1 GHz (Quantity).
Method:  straight-line fit of log10(S) against log10(nu/1 GHz),
         weighted by the errors propagated to log10(S).
Edge cases: raise ValueError for non-positive flux or errors;
            raise TypeError for numbers without units.
Libraries: numpy and astropy only.
Out of scope: curved spectra, spectral breaks, upper limits.
Reference: Bevington & Robinson (weighted least squares, error propagation).
Acceptance: a hand calculation (S(1 GHz) = 1 Jy, S(2 GHz) = 2**-0.7 Jy
            gives alpha = -0.7); noise-free spectra with alpha = -0.7,
            -1.2, +0.5; the same data in MHz and Jy; bare numbers and
            non-positive flux refused; over 1000 simulated sources,
            (alpha - true)/error has a standard deviation of 1."""

# ----------------------------------------------------------------------
md("""
# Using an LLM to write scientific code: a test-driven workflow

This notebook follows the workshop step by step, with one running example:
fitting the **spectral index** of a radio source. Its sections have the
same numbers as the sections of the handout and the slides.

Each step shows three things:

- **The prompt**: what is sent to the language model.
- **The answer**: code of the kind a model returns, prepared for this
  notebook. Real answers vary between models and between runs, but they
  make the same kinds of decision.
- **The run**: the code is written to a file and checked by the tests,
  exactly as in a real project.

Run the cells in order, from the top. To try a prompt with a model of your
choice, replace the code in a `%%writefile` cell with the model's answer
and run the tests again.

The prompts and answers are also files in the repository:
`prompts/` and `answers/`.
""")

md("""
## Setup

Installs the two packages Colab does not always have, and creates a small
project folder `work/` with the package `spectral/` and its tests.
""")
code("""
%pip install -q astropy pytest
""")
code('''
import pathlib
import shutil
import subprocess
import sys

import numpy as np
import astropy.units as u
import matplotlib.pyplot as plt

WORK = pathlib.Path("work")
shutil.rmtree(WORK, ignore_errors=True)  # start from an empty project
for folder in ("spectral", "tests", "counterexamples"):
    (WORK / folder).mkdir(parents=True)
(WORK / "spectral" / "__init__.py").write_text("")
(WORK / "pytest.ini").write_text("[pytest]\\ntestpaths = tests\\npythonpath = .\\n")
sys.path.insert(0, str(WORK.resolve()))
SNAP = pathlib.Path("snapshots")  # copies of each answer, for section 9
SNAP.mkdir(exist_ok=True)


def keep(name):
    """Keep a copy of the current answer for the Git section."""
    shutil.copy(WORK / "spectral" / "spectral_index.py", SNAP / f"{name}.py")


def run_tests(path="tests", cwd=WORK, tb="line"):
    """Run pytest in a fresh process, as on the command line."""
    res = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", f"--tb={tb}", "--color=yes",
         "-p", "no:cacheprovider", path],
        cwd=cwd, capture_output=True, text=True, check=False,
    )
    print(res.stdout.strip())
''')
md("""
**Given:** a simulation of a radio source with a **known** spectral index.
It is the independent reference of the whole workshop: the true value is
chosen here, so every fit can be compared with it.
""")
writefile("work/spectral/simulate.py", "spectral/simulate.py")

md("""
**Drawing code** for the two loop diagrams (the same file as
`tools/loops.py`). Nothing to read here; run it.
""")
LOOPS = module_body("tools/loops.py").split('if __name__ == "__main__":')[0]
LOOPS = LOOPS.replace("import numpy as np\n", "").replace(
    "import matplotlib.pyplot as plt\n", "")  # already imported in Setup
code(LOOPS)

# ----------------------------------------------------------------------
md("""
## The workflow: five steps in a loop

Two loops, one inside the other. The outer loop is spec-driven: the
specification is the source of truth, and when a check exposes a gap, the
specification changes first, then the tests, then the code. The inner
loop (Step 3) is test-driven and changes only the code.
""")
code("workflow_loop()\nplt.show()")
md("""
Steps 2 to 4 follow **test-driven development (TDD)**: tests are written
before the code and fail (red); the code is generated until they pass,
without changing them (green); then it is tidied while they stay green
(refactor). Breaking the code on purpose is a separate check on the
tests themselves (Step 4).
""")
code("tdd_loop()\nplt.show()")

# ----------------------------------------------------------------------
md("""
## 1. The example: a spectral index

The flux density of many radio sources follows a power law,
$S(\\nu) = S_0\\,(\\nu/\\nu_0)^{\\alpha}$ with $\\nu_0 = 1$ GHz. Synchrotron
emission has $\\alpha \\approx -0.7$. On log-log axes the power law is a
straight line, so $\\alpha$ is the slope of a line fitted to the measured
points. The task for the model: write this fit. It is about ten lines,
small enough to check completely.

The source used throughout: six frequencies from 0.15 to 5 GHz, true
$\\alpha = -0.70$, $S_0 = 100$ mJy, with noise.
""")
code('''
from spectral.simulate import FREQ, simulate_spectrum

flux, err = simulate_spectrum(-0.7, 100 * u.mJy, np.random.default_rng(1))
for nu, s, ds in zip(FREQ, flux, err):
    print(f"{nu:5.2f}   {s:7.1f} +/- {ds:5.1f}")
''')

# ----------------------------------------------------------------------
md(f"""
## 2. A vague request gives plausible code

**The prompt:**

```text
{prompt("prompts/0-vague-request.md")}
```

**The answer** (`answers/0-vague-answer.py`): it runs, and it makes four
decisions the request did not make, marked in the comments.
""")
code(module_body("answers/0-vague-answer.py"))
md("**The run** on the simulated source with true $\\alpha = -0.70$:")
code('''
alpha_vague = spectral_index(FREQ.to_value(u.GHz), flux.to_value(u.mJy))
print("true alpha:    -0.700")
print(f"vague answer:  {alpha_vague:+.3f}   (no uncertainty)")
''')
md("""
The wrong sign comes from the convention $S \\propto \\nu^{-\\alpha}$, and
nothing in the output says that anything is wrong. Each of the four
decisions is an error only if it differs from what the rest of the
analysis assumes, and only the person asking knows that.
""")

# ----------------------------------------------------------------------
md(f"""
## 3. Step 1: ask for assumptions before any code

**The prompt:** the same request, with an instruction not to write code.

```text
{prompt("prompts/1-assumptions-first.md").replace("{your request}", "Write a Python function that computes the spectral index of a radio\\nsource from its flux densities at several frequencies.")}
```

**The answer** is a list, not code (`answers/1-assumptions.md`). The right
column is filled in by the person asking: it becomes the specification.

{table_of("answers/1-assumptions.md")}
""")

# ----------------------------------------------------------------------
md(f"""
## 4. Step 2: specify, then write the tests

### 4.1 The specification

Every assumption of Step 1 is answered. The specification is the source of
truth: the tests below are derived from its last line, **Acceptance**,
which lists the cases whose answer is known, and the code from the tests.

```text
{SPEC_EXAMPLE}
```

The full specification is `docs/spec.md`; the template is
`prompts/2a-specify.md`.

### 4.2 The tests, written first, in a separate session

**The prompt**, in a **new** session that has not seen any code (a session
that wrote code would repeat its own reading of the specification in the
tests):

```text
{prompt("prompts/2b-tests-first.md")}
```

**The answer** (`answers/2b-tests.py`). Read every expected value and ask
where it comes from: a hand calculation, a simulation with a known input,
or an identity. None comes from the function under test.
""")
writefile("work/tests/test_spectral_index.py", "answers/2b-tests.py")
md("""
### 4.3 Red: run the tests before the function exists

The function is still empty. Every test must fail: a test that passes now
tests nothing.
""")
code('''%%writefile work/spectral/spectral_index.py
import astropy.units as u

NU0 = 1.0 * u.GHz


def fit_spectral_index(freq, flux, flux_err, nu0=NU0):
    raise NotImplementedError  # not written yet
''')
code('run_tests(tb="no")  # summary only: every test fails')

# ----------------------------------------------------------------------
md(f"""
## 5. Step 3: small pieces, each to green

One function per request. The piece is finished when its tests pass
without being changed (green); then it is tidied while they stay green
(refactor).

### 5.1 The first answer

**The prompt**, in the first session (not the test session):

```text
{prompt("prompts/3a-implement.md")}
```

**The answer** (`answers/3a-first-answer.py`):
""")
writefile("work/spectral/spectral_index.py", "answers/3a-first-answer.py",
          docstring=False)
code('run_tests()\nkeep("3a")')
md("""
Seven tests pass: the value of $\\alpha$ is right. The statistical test
fails: over 1000 simulated sources, $(\\alpha - \\alpha_{true})/\\sigma$
has a spread of 0.44 instead of 1, so the reported uncertainty is wrong.
The slip is one line: the error of $\\log_{10} S$ is
$\\sigma_S / (S \\ln 10)$, and the factor $\\ln 10$ is missing. A test of
the value alone would never have found it.

### 5.2 Fix from the failure, never by changing the test

**The prompt**, in the same session:

```text
{prompt("prompts/3b-fix-from-failure.md")}
```

**The answer** (`answers/3b-corrected-answer.py`):
""")
writefile("work/spectral/spectral_index.py", "answers/3b-corrected-answer.py",
          docstring=False)
code('run_tests()\nkeep("3b")')
md(f"""
Green: all eight tests pass, and none was changed. In a project this is
the moment to commit (section 9).

### 5.3 Refactor while the tests stay green

**The prompt:**

```text
{prompt("prompts/3c-refactor.md")}
```

**The answer** (`answers/3c-refactored.py`): the same behaviour, with
the decisions named (`LN10`, `_require_quantities`, `_to_log_space`).
""")
writefile("work/spectral/spectral_index.py", "answers/3c-refactored.py",
          docstring=False)
code('run_tests()\nkeep("3c")')
md("Still green. This is the finished function, `spectral/spectral_index.py` in the repository.")

# ----------------------------------------------------------------------
md("""
## 6. Step 4: check independently, test the tests

Green tests are worth something only if they can fail.

### 6.1 Tests that compare the code with itself

Language models readily write tests like these. Both pass on the correct
code, but neither compares with anything independent.
""")
writefile("work/counterexamples/test_tautological.py",
          "counterexamples/test_tautological.py")
code('run_tests("counterexamples")')
md("""
### 6.2 Break the code on purpose

A copy of the project gets a typical convention error: the sign of
$\\alpha$ is flipped. Both sets of tests run against the broken copy.
""")
code('''
broken = pathlib.Path("work-broken")
shutil.rmtree(broken, ignore_errors=True)
shutil.copytree(WORK, broken)
module = broken / "spectral" / "spectral_index.py"
module.write_text(module.read_text().replace(
    "return float(alpha), alpha_err,",
    "return -float(alpha), alpha_err,",  # the deliberate error
))
print("real tests:")
run_tests("tests", cwd=broken)
print("\\ntautological tests:")
run_tests("counterexamples", cwd=broken)
''')
md(f"""
Five of the eight real tests fail, as they should; the three that pass
check units and bad input, which a sign error does not touch. Both
tautological tests still pass. Breaking the code on purpose is the
quickest way to see whether a set of tests can detect anything. After
any AI change, the tests themselves must be unchanged: `git diff` of the
tests is empty (section 9).

### 6.3 Tests are cheap now: write many, and test them

Writing tests used to be the expensive part; a model writes them in
seconds. Cover more cases (both signs, units, bad input, statistics,
properties that hold for any input), and test the tests: read every
expected value, break the code on purpose, or let a mutation-testing tool
such as `mutmut` make many small changes and list the ones no test
catches. A prompt for a review in a fresh session
(`prompts/4-review-tests.md`):

```text
{prompt("prompts/4-review-tests.md")}
```
""")

# ----------------------------------------------------------------------
md("""
## 7. Figures

The same steps apply to plots. The test of a figure is data whose answer
is known.

### 7.1 A vague request: "Plot the spectrum and the fit"

**The answer** (`answers/6-figure-vague.py`):
""")
code(module_body("answers/6-figure-vague.py"))
md(f"""
Linear axes make the power law a curve that is hard to judge; there are
no units and no error bars; the fit line only joins six points.

### 7.2 A figure specification

**The prompt** (`prompts/6-specify-figure.md`):

```text
{prompt("prompts/6-specify-figure.md")}
```

**The answer** (`answers/6-figure-specified.py`):
""")
code(module_body("answers/6-figure-specified.py"))
md("""
**The check:** the fit lies on the true input (dashed), a steep spectrum
falls from left to right, and the residuals scatter around 1.
""")

# ----------------------------------------------------------------------
md(f"""
## 8. Step 5: keep the conventions

The conventions and rules are written once, in a file the tool reads at
the start of every session: `AGENTS.md` for most coding tools. In Colab,
paste it into the notebook's custom instructions for Gemini. Because it
is part of the repository, the conventions are versioned with the code.

```text
{read("AGENTS.md").rstrip()}
```
""")

# ----------------------------------------------------------------------
md("""
## 9. Git: the safety net for AI-written code

A model changes code faster than anyone can read it. Git shows exactly
what changed (`git diff`), keeps every working state (a commit at every
green), and undoes a failed attempt (`git restore`). This section replays
sections 4 to 6 with Git, in a separate folder `git-demo/`.

### 9.1 Commit the red tests on their own
""")
code('''
DEMO = pathlib.Path("git-demo")
shutil.rmtree(DEMO, ignore_errors=True)
shutil.copytree(WORK, DEMO, ignore=shutil.ignore_patterns("__pycache__"))
(DEMO / "spectral" / "spectral_index.py").write_text(
    "import astropy.units as u\\n\\nNU0 = 1.0 * u.GHz\\n\\n\\n"
    "def fit_spectral_index(freq, flux, flux_err, nu0=NU0):\\n"
    "    raise NotImplementedError  # not written yet\\n"
)
(DEMO / ".gitignore").write_text("__pycache__/\\n.pytest_cache/\\n")
%cd git-demo
!git init -q -b main
!git config user.name "Workshop" && git config user.email "workshop@example.org"
!git add -A && git commit -q -m "tests for fit_spectral_index (red)" && git tag red
!git log --oneline
''')
md("""
### 9.2 The first answer: read the change, run the tests, commit
""")
code('''
shutil.copy("../snapshots/3a.py", "spectral/spectral_index.py")
!git diff --stat
run_tests(cwd=".")
!git commit -qam "fit: first answer (uncertainty test fails)"
''')
md("""
### 9.3 The fix, as a diff

The whole correction is one line. Reading the diff before committing is
where a reviewer sees exactly what the model changed.
""")
code('''
shutil.copy("../snapshots/3b.py", "spectral/spectral_index.py")
!git --no-pager diff --color=always
run_tests(cwd=".")
!git commit -qam "fit: propagate errors with ln 10 (green)"
''')
md("""
### 9.4 Refactor, still green
""")
code('''
shutil.copy("../snapshots/3c.py", "spectral/spectral_index.py")
!git diff --stat
run_tests(cwd=".")
!git commit -qam "fit: name the decisions (refactor, green)"
''')
md("""
### 9.5 Break the code, then undo it
""")
code('''
module = pathlib.Path("spectral/spectral_index.py")
module.write_text(module.read_text().replace(
    "return float(alpha), alpha_err,", "return -float(alpha), alpha_err,"))
!git --no-pager diff --color=always
run_tests(cwd=".", tb="no")
''')
code('''
!git restore spectral/spectral_index.py
run_tests(cwd=".")
''')
md("""
### 9.6 The tests were never changed

`git diff red -- tests/` compares the tests with the red commit. No
output means no change.
""")
code('''
!git --no-pager diff red -- tests/
print("(no output above: the tests are unchanged since they were red)")
!git --no-pager log --oneline
%cd ..
''')
md(f"""
### 9.7 On GitHub

- **Pull request**: every AI change is reviewed as a diff before it
  reaches `main`; an agent such as Codex produces one by design.
- **GitHub Actions**: the file `.github/workflows/tests.yml` runs the
  tests on every push, so "all tests pass" is checked by a machine on a
  clean installation, not reported by the tool that wrote the code:

```yaml
{read(".github/workflows/tests.yml").rstrip()}
```

- **Branch protection**: nothing is merged into `main` unless the tests
  are green.
- **`.gitignore`**: data, credentials and large outputs never enter the
  repository, so they never reach an agent or a cloud service.
""")

# ----------------------------------------------------------------------
md("""
## 10. The same workflow in other tools

The tests above judge any implementation, whichever tool wrote it.

- **Codex** (an agent in the repository; handout section 10):
  `prompts/tools/codex-task.md`. The tests exist first; Codex works on a
  branch and makes them pass without editing them; check that
  `git diff main -- tests/` is empty and rerun the tests yourself.
- **GitHub Copilot in VS Code** (completion while typing; section 11):
  write the docstring from `docs/spec.md` first; accept word by word
  where a constant such as ln 10 appears; never accept an expected value
  it suggests in a test. Settings: `.vscode/settings.json`.
- **Gemini in Colab** (this notebook; section 12): put `AGENTS.md` into
  the custom instructions; ask for assumptions first in the chat panel;
  after any change, run the test cells again and use
  *Runtime > Restart session and run all*.

## Summary

| Step | In this notebook |
|---|---|
| 1 Assumptions first | section 3: the list, before any code |
| 2 Specify, then write the tests | section 4: specification; tests in a separate session; red |
| 3 Small pieces, each to green | section 5: first answer red, fix, green, refactor |
| 4 Check independently | section 6: tautological tests; break the code: 5 of 8 fail |
| 5 Keep the conventions | section 8: `AGENTS.md` |
| Git | section 9: a commit at every green; the fix as a one-line diff; tests unchanged |
""")

nb = new_notebook(cells=cells)
nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3",
                             "language": "python"}
nb.metadata["colab"] = {"provenance": [], "toc_visible": True}
out = ROOT / "workshop.ipynb"
if "--execute" in sys.argv:
    import tempfile

    from nbclient import NotebookClient

    with tempfile.TemporaryDirectory() as tmp:  # work/ is created there
        NotebookClient(nb, timeout=600, kernel_name="python3",
                       resources={"metadata": {"path": tmp}}).execute()
nbformat.write(nb, out)
print(f"wrote {out} ({len(cells)} cells)")
