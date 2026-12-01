from fractions import Fraction as F
from itertools import product

# U: unmeasured developmental environment, equally likely in either state.
# T: expression of a behavioral trait. Y: a binary reproductive outcome.
# Each row gives a probability conditional on U = 0 or U = 1.
models = {
    'beneficial': ((F(1, 2), F(1, 2)), ((F(1, 4), F(1, 4)), (F(3, 4), F(3, 4)))),
    'harmful': ((F(1, 10), F(9, 10)), ((F(7, 40), F(37, 40)), (F(3, 40), F(33, 40)))),
}

def bernoulli(p, value):
    return p if value else 1 - p

def audit(p_trait, p_outcome):
    joint = {}
    for t, y in product(range(2), repeat=2):
        joint[t, y] = sum(F(1, 2) * bernoulli(p_trait[u], t) * bernoulli(p_outcome[t][u], y) for u in range(2))
    observed = [joint[t, 1] / (joint[t, 0] + joint[t, 1]) for t in range(2)]
    intervention = [sum(row) / 2 for row in p_outcome]
    effect = intervention[1] - intervention[0]
    print('Observed joint law:', {key: str(value) for key, value in joint.items()})
    print('Observed risk difference:', observed[1] - observed[0])
    print('Risks under intervention T=0 and T=1:', *(str(p) for p in intervention))
    print('Causal risk difference:', effect)
    return joint, effect

results = {}
for name, (p_trait, p_outcome) in models.items():
    print(name)
    assert all(0 < p < 1 for p in p_trait)
    results[name] = audit(p_trait, p_outcome)

good_joint, good_effect = results['beneficial']
bad_joint, bad_effect = results['harmful']
assert good_joint == bad_joint
assert good_effect == F(1, 2) and bad_effect == -F(1, 10)
print('Total variation distance between observable laws:', sum(abs(good_joint[k] - bad_joint[k]) for k in good_joint) / 2)
print('Proof: even unlimited independent observations of T and Y cannot identify the sign of the causal effect.')
