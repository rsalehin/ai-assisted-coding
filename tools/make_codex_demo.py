"""Prepare the Codex demonstration: empty the body of fit_spectral_index.

Run on a new branch, never on main:

    git switch -c codex-demo
    python tools/make_codex_demo.py
    python -m pytest -q          # every test fails (red)
    git commit -am "Codex demo: empty fit_spectral_index"

Codex then gets prompts/tools/codex-task.md and makes the tests pass
without editing them.
"""

import pathlib
import re

MODULE = pathlib.Path(__file__).resolve().parents[1] / "spectral" / "spectral_index.py"
STUB = (
    'def fit_spectral_index(freq, flux, flux_err, nu0=NU0):\n'
    '    """Weighted power-law fit S = S0 (nu/nu0)^alpha. See docs/spec.md."""\n'
    "    raise NotImplementedError  # to be written by the agent\n"
)

text = MODULE.read_text()
head = text[: text.index("def _require_quantities")]
MODULE.write_text(re.sub(r"\nLN10 = .*\n", "\n", head).rstrip() + "\n\n\n" + STUB)
print(f"emptied {MODULE.name}; the tests are now red")
