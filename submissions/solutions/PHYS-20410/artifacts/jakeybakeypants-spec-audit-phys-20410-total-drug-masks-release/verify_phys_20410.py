from math import exp, expm1, isclose

DOSE_UG = 100.0
CLEARANCE_PER_H = 0.1
HORIZON_H = 8.0
SAMPLE_TIMES_H = (0.0, 0.5, 1.0, 2.0, 4.0, HORIZON_H)


def drug_pools(time_h, release_per_h):
    remaining_ug = DOSE_UG * exp(-CLEARANCE_PER_H * time_h)
    carrier_ug = DOSE_UG * exp(-(CLEARANCE_PER_H + release_per_h) * time_h)
    released_ug = remaining_ug * -expm1(-release_per_h * time_h)
    cleared_ug = DOSE_UG * -expm1(-CLEARANCE_PER_H * time_h)
    assert min(carrier_ug, released_ug, cleared_ug) >= 0.0
    assert isclose(carrier_ug + released_ug + cleared_ug, DOSE_UG, abs_tol=1e-12)
    return carrier_ug, released_ug


def released_exposure(release_per_h):
    carrier_loss_per_h = CLEARANCE_PER_H + release_per_h
    total_integral = -expm1(-CLEARANCE_PER_H * HORIZON_H) / CLEARANCE_PER_H
    carrier_integral = -expm1(-carrier_loss_per_h * HORIZON_H) / carrier_loss_per_h
    return DOSE_UG * (total_integral - carrier_integral)


def main():
    slow_release_per_h = 0.005
    fast_release_per_h = 1.0
    max_difference_ug = max(
        abs(sum(drug_pools(time_h, slow_release_per_h))
            - sum(drug_pools(time_h, fast_release_per_h)))
        for time_h in SAMPLE_TIMES_H
    )
    slow_exposure = released_exposure(slow_release_per_h)
    fast_exposure = released_exposure(fast_release_per_h)
    ratio = fast_exposure / slow_exposure
    assert max_difference_ug < 1e-12
    assert ratio > 40.0
    print(f'Maximum difference in either formulation\'s total-drug assay readout: {max_difference_ug:.3g} ug')
    print(f'Released-drug AUC over {HORIZON_H:g} hours, slow: {slow_exposure:.3f} ug*h, fast: {fast_exposure:.3f} ug*h')
    print(f'Identical total-drug curves conceal a {ratio:.2f}-fold exposure difference')


if __name__ == '__main__':
    main()
