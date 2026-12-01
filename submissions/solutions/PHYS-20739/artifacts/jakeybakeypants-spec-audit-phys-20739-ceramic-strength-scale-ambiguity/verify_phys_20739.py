from math import expm1, log1p

# Weakest-link models for brittle ceramic cylinders under uniform gauge stress.
# Both use the same Weibull modulus and reference coupon characteristic stress.
# Surface flaws scale with lateral gauge area; bulk flaws scale with gauge volume.
MODULUS = 6
REFERENCE_MPA = 300.0


def failure_probability(stress_mpa, linear_scale, dimension):
    hazard = linear_scale ** dimension * (stress_mpa / REFERENCE_MPA) ** MODULUS
    return -expm1(-hazard)


def main():
    # At unit scale both hazard multipliers are exactly one for every stress.
    reference_gap = max(
        abs(failure_probability(s, 1, 2) - failure_probability(s, 1, 3))
        for s in range(601)
    )
    coupon_risk = 0.001
    stress = REFERENCE_MPA * (-log1p(-coupon_risk)) ** (1 / MODULUS)
    surface = failure_probability(stress, 10, 2)
    bulk = failure_probability(stress, 10, 3)
    print(f'Max reference coupon CDF difference over 601 stresses: {reference_gap:.3g}')
    print(f'Coupon failure probability at {stress:.3f} MPa: {coupon_risk:.3%} in both models')
    print(f'At 10x linear scale: surface model {surface:.3%}; bulk model {bulk:.3%}')
    print(f'Absolute disagreement: {100 * (bulk - surface):.2f} percentage points')
    assert reference_gap == 0.0
    assert abs(failure_probability(stress, 1, 2) - coupon_risk) < 1e-12
    assert surface < 0.10 < bulk
    assert bulk - surface > 0.53


if __name__ == '__main__':
    main()
