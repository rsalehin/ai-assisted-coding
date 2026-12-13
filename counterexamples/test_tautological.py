"""Counter-example for Step 4: two tests of a kind AI tools often write.

Both always pass, whatever fit_spectral_index computes: the first takes
its expected value from the function under test, the second checks only
the type. tools/break_the_code.py shows the difference.
"""

import numpy as np
import astropy.units as u

from spectral.simulate import FREQ, simulate_spectrum
from spectral.spectral_index import fit_spectral_index


def test_alpha_is_consistent():
    flux, err = simulate_spectrum(-0.7, 100 * u.mJy, np.random.default_rng(1))
    expected = fit_spectral_index(FREQ, flux, err)[0]  # from the code itself
    assert fit_spectral_index(FREQ, flux, err)[0] == expected


def test_alpha_is_a_float():
    flux, err = simulate_spectrum(-0.7, 100 * u.mJy, np.random.default_rng(1))
    alpha = fit_spectral_index(FREQ, flux, err)[0]
    assert isinstance(alpha, float)  # checks the type, not the value
