from fractions import Fraction


def simulate(anammox_steps, dnra_steps, assimilation_steps):
    ammonium, nitrite, gas_n, biomass_n = 20, 16, 0, 0
    states = [(ammonium, nitrite, gas_n, biomass_n)]
    for anammox, dnra, assimilation in zip(
        anammox_steps, dnra_steps, assimilation_steps, strict=True
    ):
        ammonium += dnra - anammox - assimilation
        nitrite -= anammox + dnra
        gas_n += 2 * anammox
        biomass_n += assimilation
        state = (ammonium, nitrite, gas_n, biomass_n)
        assert min(state) >= 0
        assert sum(state) == 36
        states.append(state)
    return states


def dissolved_mse(predicted, observed):
    errors = [
        (prediction[column] - observation[column]) ** 2
        for prediction, observation in zip(predicted, observed, strict=True)
        for column in (0, 1)
    ]
    return Fraction(sum(errors), len(errors))


def main():
    flux = (2, 3, 4, 3)
    zero = (0,) * len(flux)
    reference = simulate(flux, zero, zero)
    alternative = simulate(zero, flux, tuple(2 * step for step in flux))
    baseline = simulate(zero, zero, zero)
    baseline_score = dissolved_mse(baseline, reference)
    alternative_score = dissolved_mse(alternative, reference)
    gas_deficit = reference[-1][2] - alternative[-1][2]
    assert alternative_score == 0 < baseline_score == Fraction(254, 5)
    assert gas_deficit == 24
    print('Synthetic benchmark scored on dissolved ammonium-N and nitrite-N')
    print(f'Baseline MSE: {float(baseline_score):.1f}; zero-anammox model MSE: {alternative_score}')
    print(f'Final reference N2-N: {reference[-1][2]}; zero-anammox model N2-N: {alternative[-1][2]}')
    print(f'Zero-anammox model misses {gas_deficit} of {reference[-1][2]} gas nitrogen units')
    print(f'Final alternative biomass-N: {alternative[-1][3]}; total nitrogen conserved in both models')


if __name__ == '__main__':
    main()
