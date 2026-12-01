from collections import Counter
from fractions import Fraction as F
from random import Random

DURATIONS = (2, 5, 10, 20)
NOISE = (F(4, 5), F(9, 10), F(1), F(11, 10), F(6, 5))
WEIGHTS = (1, 2, 4, 2, 1)
BASELINE = (F(1), F(1))
WORLD_A = {'control': BASELINE, 'active': (F(5, 4), F(1))}
WORLD_B = {'control': BASELINE, 'active': (F(4, 5), F(25, 16))}


def reproduce(duration, noise, parameters):
    encoding_rate, response_gain = parameters
    return duration * encoding_rate * response_gain * noise


def distribution(duration, parameters):
    mass = Counter()
    for noise, weight in zip(NOISE, WEIGHTS):
        mass[reproduce(duration, noise, parameters)] += F(weight, sum(WEIGHTS))
    return mass


def total_variation(a, b):
    return sum((abs(a[x] - b[x]) for x in a.keys() | b.keys()), F(0)) / 2


def mean_ratio(world, arm):
    return sum((value * prob for value, prob in distribution(10, world[arm]).items()), F(0)) / 10


def study(seed, world):
    rng = Random(seed)
    return tuple(
        (arm, duration, reproduce(duration, noise, world[arm]))
        for arm in ('control', 'active')
        for duration in DURATIONS
        for noise in rng.choices(NOISE, weights=WEIGHTS, k=200)
    )


def sample_effect(rows):
    values = {arm: [] for arm in ('control', 'active')}
    for arm, duration, response in rows:
        values[arm].append(response / duration)
    return sum(values['active']) / len(values['active']) - sum(values['control']) / len(values['control'])


def main():
    distances = [total_variation(distribution(d, WORLD_A[arm]), distribution(d, WORLD_B[arm])) for arm in WORLD_A for d in DURATIONS]
    assert max(distances) == 0
    effect_a = WORLD_A['active'][0] - WORLD_A['control'][0]
    effect_b = WORLD_B['active'][0] - WORLD_B['control'][0]
    observable_effect = mean_ratio(WORLD_A, 'active') - mean_ratio(WORLD_A, 'control')
    assert effect_a == F(1, 4) and effect_b == -F(1, 5)
    assert observable_effect == F(1, 4)
    print(f'Exact maximum total variation across {len(distances)} arm-duration cells: {max(distances)}')
    print(f'Latent encoding-rate changes: A={float(effect_a):+.1%}, B={float(effect_b):+.1%}')
    print(f'Active minus control mean reproduced/target ratio in both worlds: {observable_effect}')
    for seed, label in ((20648, 'screening'), (20649, 'independent replication')):
        a, b = study(seed, WORLD_A), study(seed, WORLD_B)
        assert a == b
        effect = sample_effect(a)
        assert effect > F(1, 5)
        print(f'{label}: {len(a)} identical trial records under paired draws; ratio contrast={float(effect):+.4f}')
    print('Pairing illustrates the equality; the exact probability laws do not depend on the seeds.')


if __name__ == '__main__':
    main()
