"""Spectral index of a radio source.

Convention (stated once, used everywhere in this repository):

    S(nu) = S0 * (nu / nu0) ** alpha,   nu0 = 1 GHz

so a steep synchrotron spectrum has a NEGATIVE index, e.g. alpha = -0.7.
Frequencies and flux densities are astropy Quantities, so a value in MHz
or mJy cannot be mistaken for one in GHz or Jy.

Step 3c (refactor): the same behaviour as 3b, with the decisions named.
The tests were rerun after this change and are still green.
"""

import numpy as np
import astropy.units as u

NU0 = 1.0 * u.GHz  # reference frequency of S0
LN10 = np.log(10.0)  # d(log10 S) = dS / (S ln 10)


def _require_quantities(**arrays):
    """Refuse bare numbers at the boundary, naming the argument."""
    for name, value in arrays.items():
        if not isinstance(value, u.Quantity):
            raise TypeError(f"{name} must be an astropy Quantity")


def _to_log_space(flux, flux_err):
    """log10 of the flux and its 1-sigma error, both as plain arrays."""
    s = flux.to_value(flux.unit)
    ds = flux_err.to_value(flux.unit)  # errors in the unit of flux
    if np.any(s <= 0) or np.any(ds <= 0):
        raise ValueError("flux and flux_err must be positive")
    return np.log10(s), ds / (s * LN10)


def fit_spectral_index(freq, flux, flux_err, nu0=NU0):
    """Weighted power-law fit S = S0 (nu/nu0)^alpha.

    Parameters
    ----------
    freq : Quantity, shape (n,)        frequencies, any frequency unit
    flux : Quantity, shape (n,)        flux densities, any flux unit
    flux_err : Quantity, shape (n,)    1-sigma errors of flux
    nu0 : Quantity                     reference frequency of S0

    Returns
    -------
    alpha, alpha_err : float           index and its 1-sigma uncertainty
    s0 : Quantity                      flux density at nu0, unit of flux
    """
    _require_quantities(freq=freq, flux=flux, flux_err=flux_err)
    x = np.log10((freq / nu0).to_value(u.dimensionless_unscaled))
    y, dy = _to_log_space(flux, flux_err)

    # Straight line y = log10(S0) + alpha * x, weighted by 1/sigma.
    # cov="unscaled": the errors are known, so do not rescale them.
    (alpha, log_s0), cov = np.polyfit(x, y, 1, w=1.0 / dy, cov="unscaled")
    alpha_err = float(np.sqrt(cov[0, 0]))
    return float(alpha), alpha_err, 10**log_s0 * flux.unit
