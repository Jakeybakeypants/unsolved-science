from fractions import Fraction as F
from math import comb


def observable(retention, retained_eff, outlet_eff):
    survival = F(1, 2)
    retained = survival * retention * retained_eff
    outlet = survival * (1 - retention) * outlet_eff
    return retained, outlet, 1 - retained - outlet


def count_law(n, probabilities):
    retained, outlet, missing = probabilities
    return {
        (i, j): comb(n, i) * comb(n - i, j)
        * retained ** i * outlet ** j * missing ** (n - i - j)
        for i in range(n + 1) for j in range(n - i + 1)
    }


low = (F(1, 4), F(4, 5), F(2, 15))
high = (F(3, 4), F(4, 15), F(2, 5))
p_low, p_high = observable(*low), observable(*high)
assert p_low == p_high == (F(1, 10), F(1, 20), F(17, 20))
a, b = count_law(12, p_low), count_law(12, p_high)
assert sum(a.values()) == sum(b.values()) == 1
tv = sum(abs(a[k] - b[k]) for k in a) / 2
assert len(a) == 91 and tv == 0

# Dividing by known survival gives the two observable products.
# Each efficiency is at most one, giving sharp retention bounds.
u, v = 2 * p_low[0], 2 * p_low[1]
lo, hi = u, 1 - v
assert (lo, hi) == (F(1, 5), F(9, 10))
for r in (lo, F(1, 2), hi):
    e_retained, e_outlet = u / r, v / (1 - r)
    assert 0 < e_retained <= 1 and 0 < e_outlet <= 1
    assert observable(r, e_retained, e_outlet) == p_low

print('True retention:', str(low[0]), 'versus', str(high[0]))
print('Shared probabilities (retained tag, outlet tag, no tag):', ', '.join(map(str, p_low)))
print('Exact total variation across 91 count outcomes for 12 atoms:', tv)
print('Identical single-atom probabilities imply identical count laws for every sample size.')
print('Sharp compatible retention interval:', str(lo), 'to', str(hi))
