"""A typical answer to the vague prompt

    "Write a Python function that computes the spectral index of a radio
     source from its flux densities at several frequencies."

The function runs and looks reasonable. It makes four decisions that the
prompt did not make, each marked below.
"""

import numpy as np


def spectral_index(freq, flux):
    """Compute the spectral index alpha, where S ~ nu^-alpha."""
    # Decision 1: the sign convention S ~ nu^-alpha (the other common one).
    # Decision 2: no weights -- every point counts equally, however noisy.
    # Decision 3: plain numbers -- MHz or GHz, mJy or Jy, nothing checks.
    slope, intercept = np.polyfit(np.log10(freq), np.log10(flux), 1)
    # Decision 4: no uncertainty is returned.
    return -slope
