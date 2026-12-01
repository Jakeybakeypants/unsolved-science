from fractions import Fraction

# Synthetic counts for sites meeting the same binary sustainability target.
# Each tuple contains successes with the intervention and with the comparator.
successes = {'stratum A': (90, 60), 'stratum B': (30, 50)}
arm_size = 100
risk_differences = {
    stratum: Fraction(intervention - comparator, arm_size)
    for stratum, (intervention, comparator) in successes.items()
}


def standardized_effect(weight_a):
    return (
        weight_a * risk_differences['stratum A']
        + (1 - weight_a) * risk_differences['stratum B']
    )


for stratum, effect in risk_differences.items():
    print(f'{stratum} risk difference: {100 * float(effect):+.1f} percentage points')

weights = (Fraction(4, 5), Fraction(1, 5))
effects = tuple(standardized_effect(weight) for weight in weights)
for weight, effect in zip(weights, effects):
    print(f'Target population with {weight} in stratum A: {100 * float(effect):+.1f} percentage points')

assert effects == (Fraction(1, 5), Fraction(-1, 10))
assert standardized_effect(Fraction(2, 5)) == 0
print('The sign flips at a 40% stratum A weight. Both estimates use identical outcome counts.')
