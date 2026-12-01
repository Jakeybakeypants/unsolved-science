from fractions import Fraction as F
from itertools import product

# U is an unobserved pre-policy risk stratum; A is policy adoption.
strata = (0, 1)
policies = (0, 1)
states = tuple(product((0, 1), repeat=2))
prior = F(1, 2)
adopt = (F(3, 4), F(1, 4))

# Each row is a risk stratum, each column a policy, and each entry
# is the probability that both crisis indicators equal one.
benefit = ((F(5, 8), F(3, 8)), (F(5, 8), F(3, 8)))
harm = ((F(1, 16), F(3, 16)), (F(13, 16), F(15, 16)))


def observational_law(risks):
    law = {}
    for a, y in product(policies, states):
        mass = F(0)
        for u in strata:
            p_a = adopt[u] if a == 1 else 1 - adopt[u]
            r = risks[u][a]
            p_y = r if y == (1, 1) else (1 - r) / 3
            mass += prior * p_a * p_y
        law[a, y] = mass
    assert sum(law.values()) == 1
    return law


def observed_risk(law, a):
    return law[a, (1, 1)] / sum(law[a, y] for y in states)


def intervention_risk(risks, a):
    return sum(prior * risks[u][a] for u in strata)


left = observational_law(benefit)
right = observational_law(harm)
tv = sum(abs(left[k] - right[k]) for k in left) / 2
assert tv == 0
print('Total variation distance on all 8 observable cells:', tv)
assert (observed_risk(left, 0), observed_risk(left, 1)) == (F(5, 8), F(3, 8))
print('Observed joint-crisis risks without and with adoption:', observed_risk(left, 0), observed_risk(left, 1))
for label, model, expected in (('Benefit model', benefit, -F(1, 4)), ('Harm model', harm, F(1, 8))):
    r0, r1 = (intervention_risk(model, a) for a in policies)
    effect = r1 - r0
    assert effect == expected
    print(label, '| intervention risks without and with adoption:', r0, r1, '| causal risk difference:', effect)
