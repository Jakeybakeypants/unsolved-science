from collections import Counter
from fractions import Fraction
from itertools import product


def build_model(high_effect):
    observed = Counter()
    intervention = [0, 0]
    for genotype, natural_strategy, brain_status, observed_orbit in product((0, 1), repeat=4):
        strategy_weight = 3 if natural_strategy == genotype else 1
        brain_weight = 3 if brain_status == natural_strategy else 1
        orbit_weight = 3 if observed_orbit == natural_strategy else 1
        weight = strategy_weight * brain_weight * orbit_weight
        orbit_under_strategy = [0, 0]
        orbit_under_strategy[natural_strategy] = observed_orbit
        orbit_under_strategy[1 - natural_strategy] = (
            1 - natural_strategy if high_effect else natural_strategy
        )
        key = (genotype, natural_strategy, brain_status, observed_orbit)
        observed[key] += weight
        for strategy in (0, 1):
            intervention[strategy] += weight * orbit_under_strategy[strategy]
    total = sum(observed.values())
    return observed, tuple(Fraction(weight, total) for weight in intervention)


def observed_risk(table, strategy, genotype, brain_status):
    bad = table[genotype, strategy, brain_status, 1]
    good = table[genotype, strategy, brain_status, 0]
    return Fraction(bad, bad + good)


def main():
    high, high_risks = build_model(True)
    low, low_risks = build_model(False)
    total = sum(high.values())
    assert total == sum(low.values()) == 128
    assert high == low and len(high) == 16 and min(high.values()) > 0
    max_gap = max(Fraction(abs(high[key] - low[key]), total) for key in high)
    observed_gaps = {
        observed_risk(table, 1, genotype, brain_status)
        - observed_risk(table, 0, genotype, brain_status)
        for table in (high, low)
        for genotype, brain_status in product((0, 1), repeat=2)
    }
    high_effect = high_risks[1] - high_risks[0]
    low_effect = low_risks[1] - low_risks[0]
    assert observed_gaps == {Fraction(1, 2)}
    assert high_effect == Fraction(3, 4) and low_effect == Fraction(-1, 4)
    print(f'Maximum observed probability gap across 16 positive cells: {max_gap}')
    print('Observed adverse orbital risk difference in every genotype and brain stratum: +50 percentage points')
    print(f'Model A intervention risks: {high_risks[0]} and {high_risks[1]}. Causal difference: {float(high_effect):+.0%}.')
    print(f'Model B intervention risks: {low_risks[0]} and {low_risks[1]}. Causal difference: {float(low_effect):+.0%}.')


if __name__ == '__main__':
    main()
