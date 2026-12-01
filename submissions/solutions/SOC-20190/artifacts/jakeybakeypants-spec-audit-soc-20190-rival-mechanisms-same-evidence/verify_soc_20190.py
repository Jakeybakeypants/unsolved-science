from fractions import Fraction as F
from math import sqrt


def observed(adoption, success):
    return {
        (a, y): sum(
            F(1, 2) * (adoption[u] if a else 1 - adoption[u])
            * (success[u][a] if y else 1 - success[u][a])
            for u in (0, 1)
        )
        for a in (0, 1) for y in (0, 1)
    }


def interventional_risks(success):
    return tuple(sum(F(1, 2) * success[u][a] for u in (0, 1)) for a in (0, 1))


# U is latent organizational readiness, A is adoption, and Y is success.
# Each row gives P(Y=1 given U=u and intervention A=a) for a=0,1.
benefit = ((F(1, 5), F(4, 5)), (F(1, 5), F(4, 5)))
harm = ((F(9, 80), F(1, 80)), (F(79, 80), F(71, 80)))
random_adoption = (F(1, 2), F(1, 2))
a = observed(random_adoption, benefit)
b = observed((F(1, 10), F(9, 10)), harm)
assert a == b == {(0, 0): F(2, 5), (0, 1): F(1, 10), (1, 0): F(1, 10), (1, 1): F(2, 5)}
assert observed(random_adoption, benefit) != observed(random_adoption, harm)

n = 10000
counts = {cell: int(n * mass) for cell, mass in a.items()}
rates = [F(counts[t, 1], counts[t, 0] + counts[t, 1]) for t in (0, 1)]
gap = rates[1] - rates[0]
se = sqrt(sum(float(r * (1 - r)) / (counts[t, 0] + counts[t, 1]) for t, r in enumerate(rates)))
print('Identical observed counts for both mechanisms at N =', n, ':', counts)
print(f'Observed success gap: {float(gap):+.1%}; 95% Wald interval for association: [{float(gap)-1.96*se:+.2%}, {float(gap)+1.96*se:+.2%}]')
for label, mechanism, expected in (('Benefit', benefit, F(3, 5)), ('Harm', harm, -F(1, 10))):
    r0, r1 = interventional_risks(mechanism)
    assert r1 - r0 == expected
    print(f'{label} mechanism: intervention risks {float(r0):.1%} and {float(r1):.1%}; causal effect {float(r1-r0):+.1%}')
print('Exact equality of the observed joint distributions implies likelihood ratio 1 for every sample of independent observed pairs, regardless of sample size.')
print('Randomized assignment separates the mechanisms; replay or review of the observed pairs does not.')
