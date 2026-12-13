# Conventions for AI coding tools in this repository

(Copy or link this file to the name your tool reads at the start of a
session. In a Colab notebook, paste it into the notebook's custom
instructions.)

## Physics
- Spectral index: S = S0 * (nu / nu0)**alpha with nu0 = 1 GHz, so steep
  synchrotron spectra have alpha < 0 (e.g. -0.7).
- Fits are done in log10 space, weighted by sigma_S / (S ln 10).

## Units
- Frequencies and flux densities are astropy Quantities; never bare numbers.
- Figures: frequency in GHz, flux density in mJy, log-log axes for spectra.

## Tests first
- The specification is docs/spec.md. Tests are written from it before the
  code, and they must fail before the code exists.
- Every expected value comes from outside the code: a hand calculation, a
  simulation with a known input, or an identity. Never from the function
  under test.
- Never change an existing test to make it pass.

## Rules
- Commit before each task, and work on a branch for it.
- Never commit data, credentials or large outputs (.gitignore).
- Write a short plan before editing code, and stop for review.
- One function per task. Run the tests after every change:
  python -m pytest -q
- Random numbers come from numpy.random.default_rng(seed).
