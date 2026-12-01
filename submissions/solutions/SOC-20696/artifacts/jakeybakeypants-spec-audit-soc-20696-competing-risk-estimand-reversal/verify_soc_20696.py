from math import expm1


def cumulative_incidence(suicide_hazard, other_death_hazard, years):
    total = suicide_hazard + other_death_hazard
    return suicide_hazard / total * -expm1(-total * years)


def main():
    # Synthetic constant cause-specific hazards per person-year.
    control = (0.00020, 0.020)
    parkinson = (0.00024, 0.100)
    hazard_ratio = parkinson[0] / control[0]
    print('Synthetic competing-risks model; not clinical evidence.')
    print(f'Cause-specific suicide-death hazard ratio: {hazard_ratio:.3f}')
    ratios = {}
    for years in (1, 10):
        control_risk = cumulative_incidence(*control, years)
        parkinson_risk = cumulative_incidence(*parkinson, years)
        ratios[years] = parkinson_risk / control_risk
        print(f'{years}-year suicide deaths per 100,000 initial participants: '
              f'PD={parkinson_risk * 100000:.2f}, control={control_risk * 100000:.2f}; '
              f'risk ratio={ratios[years]:.3f}')
    if not (hazard_ratio > 1.0 and ratios[1] > 1.0 and ratios[10] < 1.0):
        raise AssertionError('Expected estimand and time-horizon reversals')
    print('PROOF: An elevated suicide-death hazard coexists with lower 10-year '
          'suicide mortality, and the cumulative-risk comparison changes direction '
          'between years 1 and 10 in the same population model.')


if __name__ == '__main__':
    main()
