from fractions import Fraction


def evaluate(strata):
    joint = {(arm, outcome): Fraction(0) for arm in (0, 1) for outcome in (0, 1)}
    policy_risks = [Fraction(0), Fraction(0)]
    for weight, propensity, risk_without, risk_with in strata:
        assert 0 < propensity < 1
        for arm, assignment, risk in ((0, 1 - propensity, risk_without), (1, propensity, risk_with)):
            joint[arm, 1] += weight * assignment * risk
            joint[arm, 0] += weight * assignment * (1 - risk)
            policy_risks[arm] += weight * risk
    observed_risks = tuple(joint[arm, 1] / (joint[arm, 0] + joint[arm, 1]) for arm in (0, 1))
    return joint, observed_risks, tuple(policy_risks)


def main():
    f = Fraction
    randomized = ((f(1), f(1, 2), f(42, 100), f(28, 100)),)
    confounded = (
        (f(1, 2), f(4, 5), f(1, 10), f(2, 10)),
        (f(1, 2), f(1, 5), f(5, 10), f(6, 10)),
    )
    benefit_joint, benefit_observed, benefit_policy = evaluate(randomized)
    harm_joint, harm_observed, harm_policy = evaluate(confounded)
    assert benefit_joint == harm_joint
    assert benefit_observed == harm_observed == (f(42, 100), f(28, 100))
    assert benefit_policy == (f(42, 100), f(28, 100))
    assert harm_policy == (f(30, 100), f(40, 100))
    improvement = benefit_observed[0] - benefit_observed[1]
    assert improvement == f(14, 100)
    print('Both worlds have the same observed joint distribution:')
    for (arm, outcome), probability in sorted(benefit_joint.items()):
        print(f'  P(outreach={arm}, isolated={outcome}) = {float(probability):.2f}')
    print(f'Observational score: outreach to all beats no outreach by {float(100 * improvement):.0f} percentage points in both worlds.')
    for label, (baseline, candidate) in (('Randomized world', benefit_policy), ('Confounded world', harm_policy)):
        change = 100 * (candidate - baseline)
        print(f'{label}: isolation under no outreach is {float(baseline):.0%}, under outreach to all is {float(candidate):.0%}, change is {float(change):+.0f} percentage points.')


if __name__ == '__main__':
    main()
