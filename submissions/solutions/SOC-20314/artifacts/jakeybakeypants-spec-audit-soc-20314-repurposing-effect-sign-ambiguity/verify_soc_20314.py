from fractions import Fraction

HALF = Fraction(1, 2)

# Each stratum gives its population share, treatment propensity,
# and success probabilities under no repurposing and repurposing.
# Treatment is independent of potential outcomes within each stratum.
MODELS = {
    'Randomized assignment': (
        (Fraction(1), HALF, Fraction(34, 100), Fraction(64, 100)),
    ),
    'Assignment driven by unobserved readiness': (
        (HALF, Fraction(4, 5), Fraction(90, 100), Fraction(78, 100)),
        (HALF, Fraction(1, 5), Fraction(20, 100), Fraction(8, 100)),
    ),
}


def observed_joint(strata):
    joint = {(a, y): Fraction(0) for a in (0, 1) for y in (0, 1)}
    for share, propensity, untreated, treated in strata:
        assert 0 < propensity < 1
        for action, assignment, success in ((0, 1 - propensity, untreated), (1, propensity, treated)):
            joint[action, 0] += share * assignment * (1 - success)
            joint[action, 1] += share * assignment * success
    return joint


def causal_effect(strata):
    return sum(share * (treated - untreated) for share, _, untreated, treated in strata)


def main():
    randomized, confounded = MODELS.values()
    joint = observed_joint(randomized)
    assert joint == observed_joint(confounded)
    assert tuple(joint.values()) == tuple(Fraction(n, 100) for n in (33, 17, 18, 32))
    print('Identical population joint probabilities in both models:')
    for (action, success), probability in joint.items():
        print(f'  P(repurpose={action}, success={success}) = {probability}')
    rate_without = joint[0, 1] / (joint[0, 0] + joint[0, 1])
    rate_with = joint[1, 1] / (joint[1, 0] + joint[1, 1])
    gap = rate_with - rate_without
    assert gap == causal_effect(randomized) == Fraction(30, 100)
    assert causal_effect(confounded) == Fraction(-12, 100)
    print(f'Success rates by observed strategy: {float(rate_without):.0%} and {float(rate_with):.0%}')
    print(f'Observed success gap in both models: {float(gap * 100):+.0f} percentage points')
    for name, strata in MODELS.items():
        print(f'{name}, average causal effect: {float(causal_effect(strata) * 100):+.0f} percentage points')


if __name__ == '__main__':
    main()
