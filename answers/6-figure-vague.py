"""A typical answer to the vague request "Plot the spectrum and the fit".

It runs and produces a figure. The axes are linear, so a power law looks
like a curve that is hard to judge; there are no error bars and no units;
the fit line only joins the fitted values at the six measured points.
"""

import numpy as np
import astropy.units as u
import matplotlib.pyplot as plt

from spectral.simulate import FREQ, simulate_spectrum

rng = np.random.default_rng(1)  # the same source as in section 0
flux, err = simulate_spectrum(-0.7, 100 * u.mJy, rng)
freq, s = FREQ.value, flux.value

slope, intercept = np.polyfit(np.log10(freq), np.log10(s), 1)
plt.plot(freq, s, "o")
plt.plot(freq, 10**intercept * freq**slope)  # line through 6 points only
plt.xlabel("Frequency")
plt.ylabel("Flux")
plt.title("Spectrum")
plt.savefig("figure-vague.png", dpi=150)
plt.show()
