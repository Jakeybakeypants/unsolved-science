from fractions import Fraction
from itertools import product


def joint(model, intervention=None):
    counts = {(exposure, identity): 0 for exposure, identity in product(range(2), repeat=2)}
    for baseline, noise_draw in product(range(2), range(4)):
        noise = int(noise_draw == 0)
        if model == 'exposure_to_identity':
            exposure = baseline if intervention is None else intervention
            identity = exposure ^ noise
        else:
            identity = baseline
            exposure = identity ^ noise if intervention is None else intervention
        counts[exposure, identity] += 1
    return {pair: Fraction(count, 8) for pair, count in counts.items()}


def identity_rate(table):
    return sum(probability for (_, identity), probability in table.items() if identity == 1)


forward = 'exposure_to_identity'
reverse = 'identity_to_exposure'
observed = joint(forward)
alternative = joint(reverse)
max_error = max(abs(observed[pair] - alternative[pair]) for pair in observed)
assert max_error == 0
assert min(observed.values()) == Fraction(1, 8)
print('Observed joint probabilities for (0,0), (0,1), (1,0), (1,1):', ', '.join(map(str, observed.values())))
print('Maximum exact observational discrepancy:', max_error)
effects = []
for model in (forward, reverse):
    low = identity_rate(joint(model, 0))
    high = identity_rate(joint(model, 1))
    effects.append(high - low)
    print(f'{model}: do(0) rate={low}, do(1) rate={high}, causal risk difference={high - low}')
assert effects == [Fraction(1, 2), Fraction(0)]
print('Causal risk difference gap despite exact observational equivalence:', abs(effects[0] - effects[1]))
