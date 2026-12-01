from fractions import Fraction


def evaluate(treated_housing_cutoff):
    # Each matched pair has one control and one treated observation.
    # Crossing the indices balances training and housing strata exactly.
    training = [0, 0]
    homelessness = [0, 0]
    training_gains = 0
    training_losses = 0
    for training_stratum in range(10):
        for housing_stratum in range(10):
            control_pass = training_stratum < 4
            treated_pass = training_stratum < 8
            training[0] += control_pass
            training[1] += treated_pass
            homelessness[0] += housing_stratum < 3
            homelessness[1] += housing_stratum < treated_housing_cutoff
            training_gains += treated_pass and not control_pass
            training_losses += control_pass and not treated_pass
    assert training_losses == 0
    # Two-sided exact paired sign-test p-value for all discordances favoring training.
    proxy_p = Fraction(2, 2 ** training_gains)
    return tuple(training), tuple(homelessness), proxy_p


def main():
    benefit = evaluate(2)
    harm = evaluate(4)
    assert benefit[0] == harm[0] == (40, 80)
    assert benefit[2] == harm[2] < Fraction(1, 1000)
    assert benefit[1] == (30, 20)
    assert harm[1] == (30, 40)
    for label, (training, housing, p_value) in [('Benefit', benefit), ('Harm', harm)]:
        print(f'{label} world: training passes {training[0]}% to {training[1]}%, exact paired p={float(p_value):.3g}')
        print(f'{label} world: client homelessness {housing[0]}% to {housing[1]}%, change {housing[1] - housing[0]:+d} percentage points')
    print('The complete training observations match across worlds. The housing effects differ by 20 percentage points.')


if __name__ == '__main__':
    main()
