from fractions import Fraction as F


def summarize(strata):
    # Each row gives population share, adoption chance, and violation risks under both regimes.
    joint = {(adopted, violation): F(0) for adopted in (0, 1) for violation in (0, 1)}
    causal_effect = F(0)
    for share, adoption, risk_without, risk_with in strata:
        causal_effect += share * (risk_with - risk_without)
        for adopted, assignment, risk in ((0, 1 - adoption, risk_without), (1, adoption, risk_with)):
            joint[adopted, 1] += share * assignment * risk
            joint[adopted, 0] += share * assignment * (1 - risk)
    return joint, causal_effect


random_adoption = [(F(1), F(1, 2), F(1, 5), F(2, 5))]
selective_adoption = [
    (F(7, 12), F(2, 7), F(1, 10), F(0)),
    (F(5, 12), F(4, 5), F(7, 10), F(3, 5)),
]
random_joint, random_effect = summarize(random_adoption)
selective_joint, selective_effect = summarize(selective_adoption)
assert random_joint == selective_joint
assert random_effect == F(1, 5) and selective_effect == -F(1, 10)
print('Shared joint probabilities by (adoption, violation):')
for cell, probability in sorted(random_joint.items()):
    print(f'  {cell}: {probability}')
rates = [random_joint[a, 1] / (random_joint[a, 0] + random_joint[a, 1]) for a in (0, 1)]
print(f'Observed violation rates without and with adoption: {rates[0]:.0%}, {rates[1]:.0%}')
print(f'Observed difference in both models: {float(rates[1] - rates[0]) * 100:+.0f} percentage points')
print(f'Causal effect under random adoption: {float(random_effect) * 100:+.0f} percentage points')
print(f'Causal effect under selective adoption: {float(selective_effect) * 100:+.0f} percentage points')