from collections import Counter
from fractions import Fraction


def make_population(untreated_if_adopter, treated_if_nonadopter):
    population = []
    for adopted, untreated_successes, treated_successes in (
        (0, 60, treated_if_nonadopter),
        (1, untreated_if_adopter, 80),
    ):
        for person in range(100):
            population.append((adopted, int(person < untreated_successes), int(person < treated_successes)))
    return population


def observed_counts(population):
    return Counter((adopted, treated if adopted else untreated)
                   for adopted, untreated, treated in population)


def causal_effect(population):
    return Fraction(sum(treated - untreated for _, untreated, treated in population), len(population))


benefit = make_population(0, 100)
harm = make_population(95, 25)
observed = observed_counts(benefit)
assert observed == observed_counts(harm)
assert observed == {(0, 0): 40, (0, 1): 60, (1, 0): 20, (1, 1): 80}
observed_gap = Fraction(80, 100) - Fraction(60, 100)
effects = [causal_effect(benefit), causal_effect(harm)]
assert observed_gap == Fraction(1, 5)
assert effects == [Fraction(3, 5), Fraction(-1, 4)]
print('Identical observed counts (adoption, successful outcome):', sorted(observed.items()))
print(f'Observed adopter advantage in both populations: {float(observed_gap):+.1%} in probability units')
for label, effect in zip(('Benefit population', 'Harm population'), effects):
    print(f'{label}: true average effect {100 * float(effect):+.1f} percentage points')
print(f'Causal effects differ by {100 * float(effects[0] - effects[1]):.1f} percentage points with identical observed data.')
