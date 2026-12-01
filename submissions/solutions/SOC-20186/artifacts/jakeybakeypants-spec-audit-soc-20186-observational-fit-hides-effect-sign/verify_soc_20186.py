from fractions import Fraction


def observed_table(population):
    counts = {(a, y): 0 for a in (0, 1) for y in (0, 1)}
    for exposure, outcome_without, outcome_with in population:
        outcome = (outcome_without, outcome_with)[exposure]
        counts[exposure, outcome] += 1
    return counts


def average_effect(population):
    return Fraction(sum(with_ - without for _, without, with_ in population), len(population))


def main():
    # Synthetic binary exposure and response in an illustrative screening task.
    # Each row contains exposure and the two potential outcomes.
    observed_cells = [(0, 0, 40), (0, 1, 10), (1, 0, 10), (1, 1, 40)]
    populations = {}
    for label, missing_control, missing_treated in [('benefit', 0, 1), ('harm', 1, 0)]:
        population = []
        for exposure, observed, count in observed_cells:
            row = (0, observed, missing_treated) if exposure == 0 else (1, missing_control, observed)
            population.extend([row] * count)
        populations[label] = population

    benefit = observed_table(populations['benefit'])
    harm = observed_table(populations['harm'])
    total_variation = Fraction(sum(abs(benefit[cell] - harm[cell]) for cell in benefit), 200)
    association = Fraction(benefit[1, 1], 50) - Fraction(benefit[0, 1], 50)
    benefit_effect = average_effect(populations['benefit'])
    harm_effect = average_effect(populations['harm'])
    assert total_variation == 0
    assert association == Fraction(3, 5)
    assert benefit_effect == Fraction(4, 5) and harm_effect == Fraction(-1, 5)
    print(f'Identical observed cell counts in both worlds: {benefit}')
    print(f'Observed joint distributions have total variation distance {total_variation}')
    print(f'Observed difference in response rates in both worlds: {association} (+60 percentage points)')
    print(f'Average causal effect in benefit world: {benefit_effect} (+80 percentage points)')
    print(f'Average causal effect in harm world: {harm_effect} (-20 percentage points)')
    print(f'Causal effect gap: {benefit_effect - harm_effect} (100 percentage points)')


if __name__ == '__main__':
    main()
