"""Step 3a: the first answer to the specification (prepared example).

It follows every line of docs/spec.md except one detail: the error of
log10(S) is written sigma_S / S instead of sigma_S / (S ln 10). The
fitted alpha does not change (all weights change by the same factor),
so most tests pass. The reported uncertainty is 2.3 times too large,
and the statistical test, written before this code, fails.
"""

import numpy as np
import astropy.units as u

NU0 = 1.0 * u.GHz


def fit_spectral_index(freq, flux, flux_err, nu0=NU0):
    """Weighted power-law fit S = S0 (nu/nu0)^alpha."""
    for name, q in (("freq", freq), ("flux", flux), ("flux_err", flux_err)):
        if not isinstance(q, u.Quantity):
            raise TypeError(f"{name} must be an astropy Quantity")
    x = np.log10((freq / nu0).to_value(u.dimensionless_unscaled))
    s = flux.to_value(flux.unit)
    ds = flux_err.to_value(flux.unit)
    if np.any(s <= 0) or np.any(ds <= 0):
        raise ValueError("flux and flux_err must be positive")
    y = np.log10(s)
    dy = ds / s  # the factor ln(10) is missing here
    (alpha, log_s0), cov = np.polyfit(x, y, 1, w=1.0 / dy, cov="unscaled")
    return float(alpha), float(np.sqrt(cov[0, 0])), 10**log_s0 * flux.unit
