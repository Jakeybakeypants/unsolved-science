from fractions import Fraction


def observe(arm):
    observed_pass, observed_fail, missing_pass, missing_fail = arm
    return observed_pass, observed_fail, missing_pass + missing_fail


def full_pass_rate(arm):
    return Fraction(arm[0] + arm[2], sum(arm))


def rate_bounds(observed):
    passed, failed, missing = observed
    total = passed + failed + missing
    return Fraction(passed, total), Fraction(passed + missing, total)


def pp(value):
    return f'{100 * float(value):+.1f} pp'


def main():
    # Each row gives counts per 1000 for an arm-specific probability law.
    # Columns: observed pass, observed fail, missing pass, missing fail.
    # For each world, the two arm-specific laws can be coupled as independent
    # potential outcomes and then sampled under independent random assignment.
    benefit = ((420, 180, 280, 120), (300, 300, 80, 320))
    harm = ((420, 180, 40, 360), (300, 300, 280, 120))
    treated, control = map(observe, benefit)
    assert (treated, control) == tuple(map(observe, harm))
    assert Fraction(treated[2], sum(treated)) == Fraction(control[2], sum(control)) == Fraction(2, 5)
    screened_effect = Fraction(treated[0], sum(treated[:2])) - Fraction(control[0], sum(control[:2]))
    effect_benefit = full_pass_rate(benefit[0]) - full_pass_rate(benefit[1])
    effect_harm = full_pass_rate(harm[0]) - full_pass_rate(harm[1])
    t_low, t_high = rate_bounds(treated)
    c_low, c_high = rate_bounds(control)
    lower, upper = t_low - c_high, t_high - c_low
    assert screened_effect == Fraction(1, 5)
    assert effect_benefit == Fraction(8, 25) and effect_harm == Fraction(-3, 25)
    assert (lower, upper) == (Fraction(-7, 25), Fraction(13, 25))
    print('Identical observable counts per 1000 in both worlds (pass, fail, missing):')
    print(f'  Intervention: {treated}; control: {control}; attrition: 40% in both arms')
    print(f'Complete-case pass-rate contrast in either world: {pp(screened_effect)}')
    print(f'All-assigned causal pass-rate contrast: {pp(effect_benefit)} in one world, {pp(effect_harm)} in the other')
    print(f'Sharp effect bounds from the observed laws without missingness assumptions: [{pp(lower)}, {pp(upper)}]')


if __name__ == '__main__':
    main()
