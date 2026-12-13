"""Step 4: break the code on purpose and see which tests notice.

Copies the package and both test sets to a temporary folder, flips the
sign of the returned alpha there (a typical convention error), and runs
the real tests and the tautological tests against the broken copy.

Run from the repository root:  python tools/break_the_code.py
It exits with an error if no real test fails, so CI can use it.
"""

import pathlib
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
OLD = "return float(alpha), alpha_err,"
NEW = "return -float(alpha), alpha_err,"  # the deliberate error


def run(cwd, path):
    """Run pytest on path and return its one-line summary."""
    res = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
         path],
        cwd=cwd, capture_output=True, text=True, check=False,
    )
    return res.stdout.strip().splitlines()[-1].split(" in ")[0]


with tempfile.TemporaryDirectory() as tmp:
    work = pathlib.Path(tmp)
    for name in ("spectral", "tests", "counterexamples"):
        shutil.copytree(ROOT / name, work / name)
    shutil.copy(ROOT / "pytest.ini", work)
    module = work / "spectral" / "spectral_index.py"
    text = module.read_text()
    if OLD not in text:
        sys.exit("return line not found: nothing was broken")
    module.write_text(text.replace(OLD, NEW))
    real = run(work, "tests")
    print(f"{'real tests':20s} {real}")
    print(f"{'tautological tests':20s} {run(work, 'counterexamples')}")
    if "failed" not in real:  # used in CI: the tests must catch the error
        sys.exit("no real test caught the deliberate error")
