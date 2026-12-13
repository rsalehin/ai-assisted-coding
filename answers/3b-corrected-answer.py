"""Step 3b: the answer after the failing test was pasted back (prepared).

The only change from 3a is the error propagation to log10(S):
sigma_logS = sigma_S / (S ln 10). No test was changed.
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
    dy = ds / (s * np.log(10))  # corrected: error propagated to log10(S)
    (alpha, log_s0), cov = np.polyfit(x, y, 1, w=1.0 / dy, cov="unscaled")
    return float(alpha), float(np.sqrt(cov[0, 0])), 10**log_s0 * flux.unit
