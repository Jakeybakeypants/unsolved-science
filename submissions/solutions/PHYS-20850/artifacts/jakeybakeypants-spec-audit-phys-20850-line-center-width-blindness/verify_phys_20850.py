from math import isclose, pi, sqrt


def rmse(predicted, reference):
    return sqrt(sum((p - r) ** 2 for p, r in zip(predicted, reference, strict=True)) / len(reference))


def lorentzian(detuning, fwhm):
    half_width = fwhm / 2
    return half_width / (pi * (detuning ** 2 + half_width ** 2))


def main():
    # Synthetic isolated resonances: energies and intrinsic FWHMs in meV.
    # This is a counterexample to the written criterion, not a live verifier test.
    centers = (12.0, 42.0, 91.0)
    widths = (0.02, 0.04, 0.08)
    baseline_centers = tuple(e + offset for e, offset in zip(centers, (0.1, -0.1, 0.1), strict=True))
    baseline_widths = widths
    candidate_centers = centers
    candidate_widths = tuple(100 * w for w in widths)

    baseline_score = rmse(baseline_centers, centers)
    candidate_score = rmse(candidate_centers, centers)
    baseline_width_error = rmse(baseline_widths, widths)
    candidate_width_error = rmse(candidate_widths, widths)
    hbar_mev_ps = 0.6582119569
    true_lifetime = hbar_mev_ps / widths[0]
    candidate_lifetime = hbar_mev_ps / candidate_widths[0]
    true_peak = lorentzian(0.0, widths[0])
    candidate_peak = lorentzian(0.0, candidate_widths[0])

    assert isclose(baseline_score, 0.1) and candidate_score == 0.0
    assert candidate_score < baseline_score
    assert baseline_width_error == 0.0 and candidate_width_error > 5.0
    assert isclose(true_lifetime / candidate_lifetime, 100.0)
    assert isclose(true_peak / candidate_peak, 100.0)
    print(f'Center RMSE (meV): baseline={baseline_score:.6f}, candidate={candidate_score:.6f}')
    print(f'Intrinsic FWHM RMSE (meV): baseline={baseline_width_error:.6f}, candidate={candidate_width_error:.6f}')
    print(f'First resonance lifetime (ps): reference={true_lifetime:.6f}, candidate={candidate_lifetime:.6f}')
    print(f'First unit-area line peak: reference/candidate={true_peak / candidate_peak:.1f}')
    print('The candidate beats the baseline on line centers while worsening the intrinsic widths.')


if __name__ == '__main__':
    main()
