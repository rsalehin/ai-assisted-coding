"""Simulated flux measurements with a KNOWN spectral index.

A simulation is the independent check of the workshop: the true alpha is
chosen here, so any fit can be compared with it.
"""

import numpy as np
import astropy.units as u

# Six frequencies typical of a radio spectrum from low-frequency surveys
# up to a few GHz.
FREQ = np.array([0.15, 0.33, 0.61, 1.4, 3.0, 5.0]) * u.GHz
# Relative errors: low frequencies are less precise in this example.
REL_ERR = np.array([0.20, 0.15, 0.10, 0.05, 0.05, 0.05])


def simulate_spectrum(alpha, s0, rng, freq=FREQ, rel_err=REL_ERR):
    """Flux densities S0 (nu/1 GHz)^alpha with Gaussian noise.

    rng must be a seeded numpy Generator, so the result can be repeated.
    Returns (flux, flux_err) as Quantities in the unit of s0.
    """
    true = s0 * (freq / (1 * u.GHz)).to_value(u.one) ** alpha  # (n,)
    err = rel_err * true  # 1-sigma error of each point
    noise = rng.normal(0.0, 1.0, size=true.shape) * err
    return true + noise, err
