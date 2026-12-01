from fractions import Fraction

q = Fraction
half = q(1, 2)
# Each row is (P(treatment), P(progression without treatment),
# P(progression with treatment)) in one of two equally common latent strata.
low = ((half, q('0.12'), q('0.06')), ) * 2
high_a = ((q('0.2'), q('0.08'), q('0.04')),
          (q('0.8'), q('0.08'), q('0.04')))
high_b = ((q('0.2'), q('0.02'), q('0.01')),
          (q('0.8'), q('0.32'), q('0.0475')))


def observed_joint(world):
    law = {}
    for grade, strata in enumerate(world):
        for p, r0, r1 in strata:
            assert 0 < p < 1 and 0 <= r1 <= r0 <= 1
            for treated, weight, risk in ((0, 1 - p, r0), (1, p, r1)):
                for progressed, prob in ((0, 1 - risk), (1, risk)):
                    key = (grade, treated, progressed)
                    law[key] = law.get(key, 0) + half * half * weight * prob
    assert len(law) == 8 and all(mass > 0 for mass in law.values())
    assert sum(law.values()) == 1
    return law


def untreated_risk(strata):
    return sum(half * r0 for _, r0, _ in strata)


law_a = observed_joint((low, high_a))
law_b = observed_joint((low, high_b))
tv = half * sum(abs(law_a[k] - law_b[k]) for k in law_a)
assert tv == 0
prevalence = sum(mass * y for (_, _, y), mass in law_a.items())
pred = {(g, t): law_a[g, t, 1] / (law_a[g, t, 0] + law_a[g, t, 1])
        for g in range(2) for t in range(2)}


def brier(law, scores):
    return sum(mass * (scores[g, t] - y) ** 2
               for (g, t, y), mass in law.items())


baseline = brier(law_a, dict.fromkeys(pred, prevalence))
score_a = brier(law_a, pred)
score_b = brier(law_b, pred)
assert score_a == score_b < baseline
assert baseline - score_a == q('0.000875')
low_risk, a_risk, b_risk = map(untreated_risk, (low, high_a, high_b))
assert a_risk < low_risk < b_risk
print(f'Observed joint-law total variation: {tv} (exact)')
print(f'Brier: constant baseline {float(baseline):.6f}; predictor in A and B {float(score_a):.6f}; improvement {float(baseline - score_a):.6f}')
print(f'Untreated progression risk, low vs high grade: A {float(low_risk):.0%} vs {float(a_risk):.0%}; B {float(low_risk):.0%} vs {float(b_risk):.0%}')
