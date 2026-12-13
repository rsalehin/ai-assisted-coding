"""The spectrum plot written from the figure specification
(prompts/6-specify-figure.md). Each requirement is marked in a comment.
"""

import numpy as np
import astropy.units as u
import matplotlib.pyplot as plt
from matplotlib.ticker import FormatStrFormatter, NullFormatter

from spectral.simulate import FREQ, simulate_spectrum
from spectral.spectral_index import fit_spectral_index

ALPHA_TRUE, S0_TRUE = -0.7, 100 * u.mJy
rng = np.random.default_rng(1)  # the same source as in section 0
flux, err = simulate_spectrum(ALPHA_TRUE, S0_TRUE, rng)
alpha, alpha_err, s0 = fit_spectral_index(FREQ, flux, err)

nu = FREQ.to_value(u.GHz)  # (6,) plotted in GHz
s, ds = flux.to_value(u.mJy), err.to_value(u.mJy)  # plotted in mJy
grid = np.geomspace(0.1, 7.0, 200)  # (200,) dense grid for smooth lines
fit = s0.to_value(u.mJy) * grid**alpha  # model evaluated on the grid
true = S0_TRUE.to_value(u.mJy) * grid**ALPHA_TRUE  # known input

fig, (ax, res) = plt.subplots(
    2, 1, figsize=(6, 5), sharex=True, height_ratios=[3, 1]
)
ax.errorbar(nu, s, yerr=ds, fmt="o", color="#043882", label="measured")
ax.plot(grid, fit, color="#8A6D2F",
        label=f"fit: $\\alpha$ = {alpha:.2f} $\\pm$ {alpha_err:.2f}")
ax.plot(grid, true, "--", color="0.6", label="true input, $\\alpha$ = -0.70")
ax.set_xscale("log")  # a power law is a straight line on log-log axes
ax.set_yscale("log")
ax.set_ylabel("Flux density $S$ (mJy)")  # quantity, symbol and unit
ax.set_yticks([30, 50, 100, 200, 400])  # plain numbers, not 4x10^2
ax.yaxis.set_major_formatter(FormatStrFormatter("%g"))
ax.yaxis.set_minor_formatter(NullFormatter())
ax.legend(frameon=False)

model_at_data = s0.to_value(u.mJy) * nu**alpha
res.errorbar(nu, s / model_at_data, yerr=ds / model_at_data, fmt="o",
             color="#043882")  # residual panel: data / model
res.axhline(1.0, color="#8A6D2F")
res.set_xticks([0.1, 0.2, 0.5, 1, 2, 5])
res.xaxis.set_major_formatter(FormatStrFormatter("%g"))
res.xaxis.set_minor_formatter(NullFormatter())
res.set_xlabel("Frequency $\\nu$ (GHz)")
res.set_ylabel("data / fit")
fig.tight_layout()
fig.savefig("figure-specified.png", dpi=150)
plt.show()
print(f"alpha = {alpha:.3f} +/- {alpha_err:.3f} (true input: -0.700)")
