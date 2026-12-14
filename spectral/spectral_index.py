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


def fit_spectral_index(freq, flux, flux_err, nu0=NU0):
    """Weighted power-law fit S = S0 (nu/nu0)^alpha. See docs/spec.md."""
    raise NotImplementedError  # to be written by the agent
