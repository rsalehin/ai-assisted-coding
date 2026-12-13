# Specification: fit_spectral_index

This file is the Step 2a specification of the workshop. It answers every
assumption of Step 1 (prompts/1-assumptions-first.md, answers/1-assumptions.md).
The tests are written from it before any code (Step 2b), and a coding agent
such as Codex can be pointed to it instead of receiving it in every prompt.

## What it computes

The spectral index alpha of a radio source from flux densities measured at
several frequencies.

## Convention

    S(nu) = S0 * (nu / nu0)**alpha,   nu0 = 1 GHz

Steep (synchrotron) spectra therefore have alpha < 0, typically about -0.7.

## Function

    fit_spectral_index(freq, flux, flux_err, nu0=1 GHz) -> (alpha, alpha_err, s0)

Location: `spectral/spectral_index.py`.

## Inputs

| Name | Type | Shape | Unit |
|---|---|---|---|
| `freq` | astropy Quantity | (n,) | any frequency unit |
| `flux` | astropy Quantity | (n,) | any flux-density unit |
| `flux_err` | astropy Quantity | (n,) | 1-sigma errors, any flux-density unit |
| `nu0` | astropy Quantity | scalar | reference frequency, default 1 GHz |

## Outputs

| Name | Type | Meaning |
|---|---|---|
| `alpha` | float | spectral index |
| `alpha_err` | float | 1-sigma uncertainty of alpha |
| `s0` | astropy Quantity | flux density at nu0, in the unit of `flux` |

## Method

Straight-line fit of log10(S) against log10(nu / nu0), weighted least squares.
The flux errors are propagated to log10 space:

    sigma_logS = sigma_S / (S * ln 10)

The errors are taken as known: the uncertainty of alpha comes from them, not
from the scatter of the points (in numpy: `np.polyfit(..., w=1/sigma_logS,
cov="unscaled")`).

## Edge cases

- Numbers without units: raise `TypeError`.
- Non-positive flux or flux error: raise `ValueError`.

## Libraries

numpy and astropy only.

## Out of scope

Curved spectra, spectral breaks, upper limits, fitting in linear flux space.

## Reference

Weighted least squares and propagation of errors, e.g. P. R. Bevington and
D. K. Robinson, *Data Reduction and Error Analysis for the Physical
Sciences*.

## Acceptance

The cases whose answer is known. They become the tests in
`tests/test_spectral_index.py`, written before any code (Step 2b). No
expected value comes from the function itself:

- hand calculation: S(1 GHz) = 1 Jy, S(2 GHz) = 2**-0.7 Jy gives alpha = -0.7
  exactly and S0 = 1 Jy;
- noise-free simulated spectra with alpha = -0.7, -1.2 and +0.5 (both signs);
- identity: the same data in MHz and Jy give the same alpha and S0;
- bare numbers raise TypeError; non-positive flux raises ValueError;
- statistics: over 1000 simulated sources, (alpha - alpha_true) / alpha_err
  has a standard deviation between 0.9 and 1.1.
