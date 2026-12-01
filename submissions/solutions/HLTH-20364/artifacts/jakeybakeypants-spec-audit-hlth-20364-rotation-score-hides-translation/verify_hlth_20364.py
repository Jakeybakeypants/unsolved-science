from math import sqrt


def response(compliance, force_n, moment_nm):
    translation_compliance, coupling, rotation_compliance = compliance
    return (
        translation_compliance * force_n + coupling * moment_nm,
        coupling * force_n + rotation_compliance * moment_nm,
    )


def rmse(predicted, observed):
    return sqrt(sum((p - o) ** 2 for p, o in zip(predicted, observed, strict=True)) / len(observed))


def main():
    # All models use the same signed translation and rotation coordinates.
    # Compliance maps generalized load (N, N m) to displacement (m, rad).
    reference = (1e-5, 1e-4, 0.005)
    candidate = (1e-5, -1e-4, 0.005)
    baseline = (1e-5, 1e-4, 0.004)
    for diagonal, coupling, rotational in (reference, candidate, baseline):
        assert diagonal > 0 and diagonal * rotational > coupling ** 2

    moments = (-10, -8, -6, -4, -2, 2, 4, 6, 8, 10)
    reference_x, reference_theta = zip(*(response(reference, 0, m) for m in moments))
    candidate_x, candidate_theta = zip(*(response(candidate, 0, m) for m in moments))
    baseline_x, baseline_theta = zip(*(response(baseline, 0, m) for m in moments))
    candidate_score = rmse(candidate_theta, reference_theta)
    baseline_score = rmse(baseline_theta, reference_theta)
    candidate_translation_error = 1000 * rmse(candidate_x, reference_x)
    baseline_translation_error = 1000 * rmse(baseline_x, reference_x)

    assert candidate_score == 0 < baseline_score
    assert baseline_translation_error == 0
    assert candidate_translation_error > 1.3
    assert all(c * r < 0 for c, r in zip(candidate_x, reference_x, strict=True))
    print(f'Rotation RMSE in rad: baseline={baseline_score:.6f}, candidate={candidate_score:.6f}')
    print(f'Translation RMSE in mm: baseline={baseline_translation_error:.6f}, candidate={candidate_translation_error:.6f}')
    print(f'Translation at +10 N m in mm: reference={1000 * reference_x[-1]:+.3f}, candidate={1000 * candidate_x[-1]:+.3f}')
    print('With force set to zero, rotation is independent of coupling for every applied moment.')


if __name__ == '__main__':
    main()
