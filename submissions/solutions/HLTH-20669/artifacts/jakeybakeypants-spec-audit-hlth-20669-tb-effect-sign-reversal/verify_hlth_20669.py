from fractions import Fraction as F


def evaluate(strata):
    joint = {(a, y): F(0) for a in (0, 1) for y in (0, 1)}
    effect = F(0)
    for mass, treated, untreated_risk, treated_risk in strata:
        effect += mass * (treated_risk - untreated_risk)
        for a, exposure_probability, risk in (
            (0, 1 - treated, untreated_risk),
            (1, treated, treated_risk),
        ):
            joint[a, 0] += mass * exposure_probability * (1 - risk)
            joint[a, 1] += mass * exposure_probability * risk
    return joint, effect


def brier(joint, predictions):
    return sum(mass * (predictions[a] - y) ** 2 for (a, y), mass in joint.items())


def main():
    randomized = [(F(1), F(1, 2), F(4, 100), F(9, 100))]
    confounded = [
        (F(1, 2), F(1, 5), F(2, 100), F(1, 100)),
        (F(1, 2), F(4, 5), F(12, 100), F(11, 100)),
    ]
    joint_a, effect_a = evaluate(randomized)
    joint_b, effect_b = evaluate(confounded)
    assert joint_a == joint_b
    assert (effect_a, effect_b) == (F(5, 100), -F(1, 100))

    risks = tuple(joint_a[a, 1] / (joint_a[a, 0] + joint_a[a, 1]) for a in (0, 1))
    pooled = joint_a[0, 1] + joint_a[1, 1]
    baseline = brier(joint_a, (pooled, pooled))
    score = brier(joint_a, risks)
    assert score == brier(joint_b, risks)
    assert baseline == brier(joint_b, (pooled, pooled))
    assert baseline - score == F(1, 1600)

    print('Identical joint probabilities in both worlds:')
    for (a, y), probability in sorted(joint_a.items()):
        print(f'  P(ICI={a}, TB={y}) = {probability}')
    print(f'Observed TB risks: untreated {float(risks[0]):.1%}, treated {float(risks[1]):.1%}')
    print(f'Causal risk differences: randomized {float(100 * effect_a):+.1f} pp, confounded {float(100 * effect_b):+.1f} pp')
    print(f'Brier score in both worlds: pooled baseline {float(baseline):.6f}, exposure-only forecast {float(score):.6f}')
    print(f'Exact improvement over the illustrative baseline: {float(baseline - score):.6f}')


if __name__ == '__main__':
    main()
