from fractions import Fraction as F
from itertools import product


def exact_laws(adoption, nonhuman_success):
    observed = {}
    intervention = {}
    for a in (0, 1):
        human_success = F(2 + a, 4)
        intervention[a] = sum(F(1, 2) * nonhuman_success[u][a] for u in (0, 1))
        for h, y in product((0, 1), repeat=2):
            p_h = human_success if h else 1 - human_success
            mass = F(0)
            for u in (0, 1):
                p_a = adoption[u] if a else 1 - adoption[u]
                p_y = nonhuman_success[u][a] if y else 1 - nonhuman_success[u][a]
                mass += F(1, 2) * p_a * p_h * p_y
            observed[a, h, y] = mass
    assert sum(observed.values()) == 1
    return observed, intervention


benefit = exact_laws((F(1, 2), F(1, 2)), ((F(2, 5), F(3, 5)), (F(2, 5), F(3, 5))))
harm = exact_laws((F(1, 10), F(9, 10)), ((F(7, 20), F(3, 20)), (F(17, 20), F(13, 20))))
p, do_benefit = benefit
q, do_harm = harm
tv = sum(abs(p[k] - q[k]) for k in p) / 2
assert tv == 0
rates = [sum(p[a, h, 1] for h in (0, 1)) / sum(p[a, h, y] for h, y in product((0, 1), repeat=2)) for a in (0, 1)]
contrast = rates[1] - rates[0]
assert contrast == F(1, 5)
assert do_benefit[1] - do_benefit[0] == F(1, 5)
assert do_harm[1] - do_harm[0] == -F(1, 5)
print(f'Total variation between full observed laws P(adoption, human success, nonhuman success): {tv}')
print(f'Observed nonhuman success, no adoption versus adoption: {float(rates[0]):.0%} versus {float(rates[1]):.0%} in both worlds')
for name, law in [('Benefit world', do_benefit), ('Harm world', do_harm)]:
    print(f'{name}: intervention success {float(law[0]):.0%} versus {float(law[1]):.0%}; causal effect {100 * float(law[1] - law[0]):+.0f} percentage points')
print('Adoption probabilities in the harm world are 10% and 90% in the two latent strata, so the reversal does not require deterministic assignment.')
