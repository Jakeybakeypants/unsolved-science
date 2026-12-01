from fractions import Fraction as F
from itertools import product

# Each row gives the stratum mass, exposure probability, and the
# probabilities of high motivation under no exposure and exposure.
randomized = [(F(1), F(1, 2), F(1, 4), F(3, 4))]
confounded = [
    (F(1, 2), F(1, 7), F(1, 8), F(0)),
    (F(1, 2), F(6, 7), F(1), F(7, 8)),
]


def observed_joint(strata):
    joint = {}
    for a, y in product((0, 1), repeat=2):
        joint[a, y] = F(0)
        for mass, exposure, p0, p1 in strata:
            p_a = exposure if a else 1 - exposure
            p_high = p1 if a else p0
            p_y = p_high if y else 1 - p_high
            joint[a, y] += mass * p_a * p_y
    return joint


def causal_effect(strata):
    return sum(mass * (p1 - p0) for mass, _, p0, p1 in strata)


def main():
    joint = observed_joint(randomized)
    assert joint == observed_joint(confounded)
    assert all(0 < exposure < 1 for _, exposure, _, _ in confounded)
    exposed = joint[1, 1] / (joint[1, 0] + joint[1, 1])
    unexposed = joint[0, 1] / (joint[0, 0] + joint[0, 1])
    gap = exposed - unexposed
    effect_randomized = causal_effect(randomized)
    effect_confounded = causal_effect(confounded)
    assert (gap, effect_randomized, effect_confounded) == (F(1, 2), F(1, 2), F(-1, 8))
    for (a, y), probability in joint.items():
        print(f'Both models: P(A={a}, Y={y}) = {probability}')
    print(f'Observed motivation gap in both models: {100 * float(gap):+.1f} percentage points')
    print(f'True effect in randomized model: {100 * float(effect_randomized):+.1f} percentage points')
    print(f'True effect in confounded model: {100 * float(effect_confounded):+.1f} percentage points')


if __name__ == '__main__':
    main()
