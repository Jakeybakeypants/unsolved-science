from fractions import Fraction
from itertools import product


STRATA = (0, 1)
ADS = (0, 1)
STRATUM_WEIGHT = Fraction(1, 2)
HIGH_CREATIVITY_PROBABILITY = (Fraction(1, 5), Fraction(4, 5))


def observed_table(purchase_rates):
    table = {}
    for ad, purchase in product(ADS, (0, 1)):
        probability = Fraction(0)
        for stratum in STRATA:
            high_probability = HIGH_CREATIVITY_PROBABILITY[stratum]
            ad_probability = high_probability if ad else 1 - high_probability
            purchase_rate = purchase_rates[stratum][ad]
            outcome_probability = purchase_rate if purchase else 1 - purchase_rate
            probability += STRATUM_WEIGHT * ad_probability * outcome_probability
        table[ad, purchase] = probability
    return table


def purchase_rate_under_assignment(purchase_rates, ad):
    return sum(STRATUM_WEIGHT * purchase_rates[stratum][ad] for stratum in STRATA)


def main():
    positive_world = ((Fraction(4, 10), Fraction(6, 10)),) * 2
    negative_world = (
        (Fraction(3, 10), Fraction(2, 10)),
        (Fraction(8, 10), Fraction(7, 10)),
    )
    observed = observed_table(positive_world)
    assert observed == observed_table(negative_world)
    assert sum(observed.values()) == 1
    assert all(probability > 0 for probability in observed.values())
    low, high = (
        observed[ad, 1] / (observed[ad, 0] + observed[ad, 1]) for ad in ADS
    )
    assert (low, high) == (Fraction(2, 5), Fraction(3, 5))
    print('Exact shared joint probabilities for (ad, purchase):',
          {cell: str(probability) for cell, probability in observed.items()})
    print(f'Shared observational purchase lift: {float(high - low):+.0%} (percentage points)')
    for label, rates, expected_effect in (
        ('Positive-effect world', positive_world, Fraction(1, 5)),
        ('Negative-effect world', negative_world, Fraction(-1, 10)),
    ):
        assigned_low, assigned_high = (
            purchase_rate_under_assignment(rates, ad) for ad in ADS
        )
        effect = assigned_high - assigned_low
        assert effect == expected_effect
        print(f'{label}: assigned purchase rates {float(assigned_low):.0%} and '
              f'{float(assigned_high):.0%}, causal lift {float(effect):+.0%} (percentage points)')
    print('The observed ad and purchase distribution cannot identify the sign of the causal effect.')


if __name__ == '__main__':
    main()
