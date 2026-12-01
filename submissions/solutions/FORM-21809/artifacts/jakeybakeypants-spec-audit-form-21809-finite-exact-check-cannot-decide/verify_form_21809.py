from fractions import Fraction as F
import random

# FORM-21809 spec audit.
# The catalog statement is a generic template and never states the Colao-Marino question.
# The criteria accept 'exact algebraic/numeric verification with zero approximation'.
# The underlying topic (convergence of Krasnoselskii-Mann iterations for non-self
# nonexpansive maps) is an asymptotic statement over infinite families of maps and spaces.
# A finite exact-rational certificate cannot decide it.
# Below, two nonexpansive maps on C=[0,inf) are indistinguishable by an exact
# finite-prefix check, yet one has a fixed point and its KM iteration converges,
# while the other has no fixed point and its iteration diverges.

N = 1000
alpha = F(1, 2)

def Tb(x):
    return x + 1            # nonexpansive, no fixed point

def Ta(x):
    return min(x + 1, F(N + 1))   # nonexpansive, unique fixed point N+1

def proj(x):
    return max(F(0), x)     # projection onto C=[0,inf)

def km(T, x0, n):
    xs = [x0]
    x = x0
    for _ in range(n):
        x = proj((1 - alpha) * x + alpha * T(x))
        xs.append(x)
    return xs

# 1. Both maps are 1-Lipschitz (exact rational spot check)
random.seed(1)
for T in (Ta, Tb):
    for _ in range(2000):
        u = F(random.randint(0, 3000), random.randint(1, 7))
        v = F(random.randint(0, 3000), random.randint(1, 7))
        assert abs(T(u) - T(v)) <= abs(u - v)
print('Both maps verified 1-Lipschitz on 2000 random exact rational pairs each')

# 2. Exact finite prefix: identical for 2N steps
K = 2 * N
xa = km(Ta, F(0), K + 300)
xb = km(Tb, F(0), K + 300)
prefix_equal = all(xa[i] == xb[i] for i in range(K + 1))
print('Exact iterates identical for first', K, 'steps:', prefix_equal)
print('Prefix residual |x-Tx| at step', K, ': Ta =', float(abs(xa[K] - Ta(xa[K]))),
      ' Tb =', float(abs(xb[K] - Tb(xb[K]))))

# 3. Opposite asymptotic behaviour
ra = abs(xa[-1] - Ta(xa[-1]))
rb = abs(xb[-1] - Tb(xb[-1]))
print('After', K + 300, 'steps: Ta residual =', float(ra), '(-> 0, converges to N+1=%d)' % (N + 1))
print('After', K + 300, 'steps: Tb residual =', float(rb), '(constant 1, iterate diverges, x =', float(xb[-1]), ')')
assert prefix_equal and ra < F(1, 10**30) and rb == 1

print('PROOF: an exact zero-approximation finite check passes identically for a convergent '
      'and a divergent instance, so exact_numeric_verifier cannot validate or refute a '
      'convergence/fixed-point claim. Any finite exact certificate (e.g. for a toy map) '
      'satisfies the criteria text without addressing the stated open question.')
