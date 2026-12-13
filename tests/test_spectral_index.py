"""Step 2b: tests written from docs/spec.md BEFORE any implementation.

Written in a separate session that saw the specification and not the
code (prompt: prompts/2b-tests-first.md). No expected value comes from
fit_spectral_index itself: each comes from a hand calculation, from a
simulation with a known input, or from an identity.
"""

import numpy as np
import astropy.units as u
import pytest

from spectral.simulate import FREQ, simulate_spectrum
from spectral.spectral_index import fit_spectral_index


def test_hand_calculation_two_points():
    # By hand: S(1 GHz) = 1 Jy and S(2 GHz) = 2**-0.7 Jy = 0.6156 Jy,
    # so alpha = log(0.6156) / log(2) = -0.7 exactly, and S0 = 1 Jy.
    freq = [1.0, 2.0] * u.GHz
    flux = [1.0, 2**-0.7] * u.Jy
    alpha, _, s0 = fit_spectral_index(freq, flux, [0.01, 0.01] * u.Jy)
    assert alpha == pytest.approx(-0.7, abs=1e-12)
    assert s0.to_value(u.Jy) == pytest.approx(1.0, rel=1e-12)


@pytest.mark.parametrize("alpha_true", [-0.7, -1.2, +0.5])
def test_noise_free_simulation_both_signs(alpha_true):
    # Known input, no noise: the fit must return it exactly, for steep
    # (negative) and inverted (positive) spectra alike.
    rng = np.random.default_rng(0)
    tiny = np.full(FREQ.shape, 1e-12)  # errors only to weight the fit
    flux, err = simulate_spectrum(alpha_true, 100 * u.mJy, rng, rel_err=tiny)
    alpha, _, s0 = fit_spectral_index(FREQ, flux, err)
    assert alpha == pytest.approx(alpha_true, abs=1e-9)
    assert s0.to_value(u.mJy) == pytest.approx(100.0, rel=1e-9)


def test_units_do_not_change_the_result():
    # Identity: the same data in MHz and Jy give the same alpha and S0.
    rng = np.random.default_rng(3)
    flux, err = simulate_spectrum(-0.7, 100 * u.mJy, rng)
    a1, _, s1 = fit_spectral_index(FREQ, flux, err)
    a2, _, s2 = fit_spectral_index(FREQ.to(u.MHz), flux.to(u.Jy), err.to(u.Jy))
    assert a1 == pytest.approx(a2, abs=1e-12)
    assert s1.to_value(u.mJy) == pytest.approx(s2.to_value(u.mJy), rel=1e-12)


def test_bare_numbers_are_refused():
    # Specification, edge cases: numbers without units raise TypeError.
    with pytest.raises(TypeError):
        fit_spectral_index(np.array([1.0, 2.0]), [1, 2] * u.Jy, [1, 1] * u.Jy)


def test_non_positive_flux_is_refused():
    # Specification, edge cases: non-positive flux raises ValueError.
    with pytest.raises(ValueError):
        fit_spectral_index([1, 2] * u.GHz, [1, 0] * u.Jy, [1, 1] * u.Jy)


def test_reported_uncertainty_matches_scatter():
    # Statistics: over 1000 simulated sources, (alpha - true) / error must
    # have a standard deviation of 1. With 1000 values that standard
    # deviation is itself uncertain by about 1/sqrt(2000) = 0.022, so
    # 0.9 to 1.1 is about 4.5 of those uncertainties wide.
    rng = np.random.default_rng(42)
    pulls = []
    for _ in range(1000):
        flux, err = simulate_spectrum(-0.7, 100 * u.mJy, rng)
        alpha, alpha_err, _ = fit_spectral_index(FREQ, flux, err)
        pulls.append((alpha + 0.7) / alpha_err)
    assert 0.9 < np.std(pulls) < 1.1
