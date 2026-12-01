from math import isclose

PRESENT_SURFACE_KM = 5.0
WINDOW_MYR = 10.0
GRADIENT_C_PER_KM = 25.0
EROSION_KM_PER_MYR = 0.6
AGE_SIGMA_MYR = 0.05


def surface_height(lookback, rock_uplift):
    surface_uplift = rock_uplift - EROSION_KM_PER_MYR
    return PRESENT_SURFACE_KM - surface_uplift * lookback


def sample_temperature(lookback, present_depth, rock_uplift):
    rock_height = PRESENT_SURFACE_KM - present_depth - rock_uplift * lookback
    depth = surface_height(lookback, rock_uplift) - rock_height
    return GRADIENT_C_PER_KM * depth


def closure_age(depth, closure_temp, rock_uplift):
    now = sample_temperature(0.0, depth, rock_uplift)
    past = sample_temperature(WINDOW_MYR, depth, rock_uplift)
    assert now < closure_temp < past
    return WINDOW_MYR * (closure_temp - now) / (past - now)


def main():
    rates = (0.6, 0.9)
    datasets = (
        ('screening', ((0.0, 60.0, 4.0), (0.0, 90.0, 6.0), (0.0, 120.0, 8.0))),
        ('held-out age check', ((1.0, 70.0, 3.0), (2.0, 110.0, 4.0))),
    )
    for rate in rates:
        print(f'Rock uplift rate: {rate:.2f} km/Myr')
        for label, observations in datasets:
            ages = [closure_age(d, temp, rate) for d, temp, _ in observations]
            chi2 = sum(((age - row[2]) / AGE_SIGMA_MYR)**2 for age, row in zip(ages, observations))
            assert chi2 < 1e-20
            print(f'  {label}: ages {[round(age, 6) for age in ages]} Myr, chi-square {chi2:.3g}')
    for t in range(11):
        for depth in (0.0, 1.0, 2.0):
            assert isclose(sample_temperature(t, depth, rates[0]), sample_temperature(t, depth, rates[1]), abs_tol=1e-10)
    heights = tuple(surface_height(WINDOW_MYR, rate) for rate in rates)
    rock_uplift_gap = (rates[1] - rates[0]) * WINDOW_MYR
    assert isclose(abs(heights[0] - heights[1]), 3.0)
    assert isclose(rock_uplift_gap, 3.0)
    print(f'Both match present elevation: {PRESENT_SURFACE_KM:.1f} km')
    print(f'Paleoelevation at 10 Myr: {heights[0]:.1f} vs {heights[1]:.1f} km')
    print(f'Cumulative rock uplift differs by {rock_uplift_gap:.1f} km despite identical age predictions.')
    print('Synthetic identifiability counterexample, not an execution of the pending verifier.')


if __name__ == '__main__':
    main()
