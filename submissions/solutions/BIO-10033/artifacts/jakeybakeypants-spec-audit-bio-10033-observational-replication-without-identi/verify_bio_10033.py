from fractions import Fraction as F
from itertools import product

CELLS = tuple(product((0, 1), repeat=2))

def mass(value, p):
    return p if value else 1 - p

# X is a hypothetical developmental marker; Y=1 means right-handed.
# Model A: X is exogenous and causally affects Y.
y_given_x = (F(17, 20), F(19, 20))
a = {(x, y): F(1, 2) * mass(y, y_given_x[x]) for x, y in CELLS}

# Model B: U affects X and Y, but X has no causal effect on Y.
x_given_u = (F(1, 4), F(3, 4))
y_given_u = (F(4, 5), F(1))
b = {(x, y): sum(F(1, 2) * mass(x, x_given_u[u]) * mass(y, y_given_u[u])
                 for u in (0, 1)) for x, y in CELLS}

assert sum(a.values()) == sum(b.values()) == 1
assert a == b and all(p > 0 for p in a.values())
prevalence = sum(a[x, 1] for x in (0, 1))
observed = tuple(a[x, 1] / (a[x, 0] + a[x, 1]) for x in (0, 1))
tv = sum(abs(a[cell] - b[cell]) for cell in CELLS) / 2
# Setting X preserves the Y mechanism in A and the distribution of U in B.
do_a = y_given_x
do_b = (sum(y_given_u) / 2,) * 2
rd_a = do_a[1] - do_a[0]
rd_b = do_b[1] - do_b[0]
assert (prevalence, observed, tv, rd_a, rd_b) == (
    F(9, 10), (F(17, 20), F(19, 20)), F(0), F(1, 10), F(0))
print('Shared joint probabilities P(X,Y):', a)
print(f'Shared right-handed prevalence: {float(prevalence):.1%}')
print(f'Shared observed rates: X=0 {float(observed[0]):.1%}, X=1 {float(observed[1]):.1%}')
print(f'Observational total variation distance: {tv}')
print(f'Interventional risk difference: model A {100 * float(rd_a):+.1f} percentage points; model B {100 * float(rd_b):+.1f} percentage points')
