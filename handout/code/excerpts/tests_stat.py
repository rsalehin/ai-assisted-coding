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
