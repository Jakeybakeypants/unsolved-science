from fractions import Fraction
from itertools import product

STATES = (0, 1)


def bernoulli(outcome, probability):
    return probability if outcome else 1 - probability


def probability_of_exposure(confounded, latent):
    return Fraction(1 + 4 * latent, 6) if confounded else Fraction(1, 2)


def probability_of_illness(confounded, exposure, latent):
    if confounded:
        return Fraction(1 + 6 * latent, 8)
    return Fraction(1 + 2 * exposure, 4)


def observational_table(confounded):
    return {
        (exposure, illness): sum(
            Fraction(1, 2)
            * bernoulli(exposure, probability_of_exposure(confounded, latent))
            * bernoulli(illness, probability_of_illness(confounded, exposure, latent))
            for latent in STATES
        )
        for exposure, illness in product(STATES, repeat=2)
    }


def intervention_risk(confounded, exposure):
    return sum(
        Fraction(1, 2) * probability_of_illness(confounded, exposure, latent)
        for latent in STATES
    )


def brier_score(table, predictions):
    return sum(
        mass * (predictions[exposure] - illness) ** 2
        for (exposure, illness), mass in table.items()
    )


def main():
    causal = observational_table(False)
    confounded = observational_table(True)
    assert causal == confounded
    assert causal == dict(zip(product(STATES, repeat=2), map(Fraction, ('3/8', '1/8', '1/8', '3/8'))))
    baseline = {exposure: sum(causal[other, 1] for other in STATES) for exposure in STATES}
    predictor = {
        exposure: causal[exposure, 1] / sum(causal[exposure, illness] for illness in STATES)
        for exposure in STATES
    }
    for label, world, table in (
        ('Causal exposure', False, causal),
        ('Confounded exposure', True, confounded),
    ):
        baseline_score = brier_score(table, baseline)
        predictor_score = brier_score(table, predictor)
        risk_difference = intervention_risk(world, 1) - intervention_risk(world, 0)
        assert baseline_score == Fraction(1, 4)
        assert predictor_score == Fraction(3, 16)
        assert risk_difference == (0 if world else Fraction(1, 2))
        relative_gain = (baseline_score - predictor_score) / baseline_score
        print(f'{label}: baseline Brier={baseline_score}, predictor Brier={predictor_score}, relative improvement={float(relative_gain):.0%}, intervention risk difference={float(risk_difference):.0%}')
    print('Both worlds have exactly the same joint distribution of observed exposure and illness.')


if __name__ == '__main__':
    main()
