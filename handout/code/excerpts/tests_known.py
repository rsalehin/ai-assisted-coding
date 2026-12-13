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
