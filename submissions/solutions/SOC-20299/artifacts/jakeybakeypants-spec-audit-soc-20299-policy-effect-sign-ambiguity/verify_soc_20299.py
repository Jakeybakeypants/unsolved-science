from fractions import Fraction


def make_population(beneficial):
    population = []
    for participant in range(100):
        exposed = int(participant < 50)
        if exposed:
            y0 = int(not beneficial)
            y1 = int(participant < 40)
        else:
            y0 = int(participant < 60)
            y1 = int(beneficial)
        population.append((exposed, y0, y1))
    return population


def observed_records(population):
    return [(participant, exposed, y1 if exposed else y0)
            for participant, (exposed, y0, y1) in enumerate(population)]


def outcome_rate(records, exposure):
    outcomes = [outcome for _, exposed, outcome in records if exposed == exposure]
    return Fraction(sum(outcomes), len(outcomes))


def average_effect(population):
    return Fraction(sum(y1 - y0 for _, y0, y1 in population), len(population))


def main():
    beneficial = make_population(True)
    harmful = make_population(False)
    records = observed_records(beneficial)
    assert records == observed_records(harmful)
    exposed_rate = outcome_rate(records, 1)
    unexposed_rate = outcome_rate(records, 0)
    observed_gap = exposed_rate - unexposed_rate
    upper = average_effect(beneficial)
    lower = average_effect(harmful)
    assert (exposed_rate, unexposed_rate) == (Fraction(4, 5), Fraction(1, 5))
    assert (observed_gap, lower, upper) == (Fraction(3, 5), Fraction(-1, 5), Fraction(4, 5))
    print(f'Identical individual records in both scenarios: {len(records)}')
    print(f'Observed success rates: {float(exposed_rate):.0%} exposed, {float(unexposed_rate):.0%} unexposed')
    print(f'Observed difference: {100 * float(observed_gap):+.0f} percentage points')
    print(f'True average effect in beneficial scenario: {100 * float(upper):+.0f} percentage points')
    print(f'True average effect in harmful scenario: {100 * float(lower):+.0f} percentage points')
    print('The two scenarios attain the sharp binary-outcome bounds by setting every missing potential outcome to its corresponding extreme.')


if __name__ == '__main__':
    main()
