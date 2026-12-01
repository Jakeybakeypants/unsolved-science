from fractions import Fraction

# All four conditions use the same NASA-data STEM lesson and transfer test.
# H and A indicate added human and AI scaffolding, respectively.
# Each learner has a uniformly distributed latent rank from 0 to 99.
# Shared ranks make both scaffolds non-harmful for every learner in each world.
def pass_rates(thresholds):
    return {
        arm: Fraction(sum(rank < threshold for rank in range(100)), 100)
        for arm, threshold in thresholds.items()
    }


def interaction(rates):
    return rates['HA'] - rates['H'] - rates['A'] + rates['00']


negative = pass_rates({'00': 15, 'H': 60, 'A': 60, 'HA': 85})
positive = pass_rates({'00': 55, 'H': 60, 'A': 60, 'HA': 85})
observed_arms = ('H', 'A', 'HA')
# For binary outcomes, equal pass rates imply identical arm-wise outcome laws.
assert all(negative[arm] == positive[arm] for arm in observed_arms)
for rates in (negative, positive):
    assert rates['00'] <= min(rates['H'], rates['A'])
    assert max(rates['H'], rates['A']) <= rates['HA']
    assert rates['HA'] - max(rates['H'], rates['A']) == Fraction(1, 4)
assert interaction(negative) == -Fraction(1, 5)
assert interaction(positive) == Fraction(1, 5)
print('Identical observed transfer pass rates: ' + ', '.join(
    f'{arm}={float(negative[arm]):.0%}' for arm in observed_arms
))
print('Combined arm beats the best single scaffold by 25 percentage points in both worlds.')
for label, rates in [('negative', negative), ('positive', positive)]:
    print(f'{label}: unobserved base lesson={float(rates["00"]):.0%}, '
          f'additive interaction={100 * float(interaction(rates)):+.0f} percentage points')
print('No sample size or exact reproduction of the three observed arms identifies the interaction sign.')
