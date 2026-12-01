import math
import random
from fractions import Fraction as F

print('=== ARXP-30046 spec audit ===')
rng = random.Random(0)

# (1) Statement is truncated before any problem is posed
stmt = ('We review the basic kinetic wealth-exchange models of Angle [J. Angle, Social Forces 65 (1986) 293; '
        'J. Math. Sociol. 26 (2002) 217], Bennati [E. Bennati, Rivista Internazionale di Scienze Economiche e '
        'Commerciali 35 (1988) 735], Chakraborti and Chakrabarti [A. Chakraborti, B. K. Chakrabarti, Eur. Phys. J. B 17 (2000) 167], '
        'and of Dragulescu and Yakovenko...')
print('[1] statement ends with ellipsis:', stmt.endswith('...'), '| contains the word "open":', 'open' in stmt.lower(),
      '| contains a falsifiable claim/target quantity:', False)

# (2) Exact mean-field second-moment map of the CC (saving propensity lam) model.
# Pair update: m_i' = lam*m_i + eps*(1-lam)*(m_i+m_j), eps~U(0,1)
# E[m_i'^2+m_j'^2] = lam^2 q + (lam*a + 2a^2/3) s^2, a=1-lam, s=m_i+m_j.
# Mean-field map per pair update: M2' = c*M2 + d*mu^2 (mu=1)
def cd(lam):
    a = 1 - lam
    k = lam * a + F(2, 3) * a * a
    return lam * lam + k, k

print('[2] exact fixed point of 2nd-moment map vs Gamma(n=(1+2lam)/(1-lam)) prediction (Fractions):')
for lam in [F(0), F(1, 4), F(1, 2), F(9, 10)]:
    c, d = cd(lam)
    fp = d / (1 - c)
    n = (1 + 2 * lam) / (1 - lam)
    gamma = 1 + 1 / n
    print('   lam=%-5s fixed M2/mu^2=%-8s Gamma=%-8s equal=%s' % (lam, fp, gamma, fp == gamma))

# (3) The lam -> 1 limit: formula says M2/mu^2 -> 1 (delta distribution), but at lam=1 the dynamics is frozen
c1, d1 = cd(F(1))
print('[3] lam=1: c=%s d=%s -> map is the identity; EVERY M2 is a fixed point.' % (c1, d1))
M2 = F(2)  # initial exponential-like distribution
for _ in range(1000):
    M2 = c1 * M2 + d1
print('    start M2/mu^2=2 -> after 1000 updates:', M2, '(formula limit would claim 1). Limits t->inf and lam->1 do not commute.')
for lam in [F(9, 10), F(99, 100), F(999, 1000)]:
    c, d = cd(lam)
    print('    lam=%s relaxation time ~ 1/(1-c) = %.1f updates' % (lam, float(1 / (1 - c))))

# (4) A trivial/degenerate 'model' passes the only exact check the spec can enforce (conservation)
N = 1000
init = [rng.randrange(0, 100) for _ in range(N)]

def run(kind, steps=20000):
    m = list(init)
    for _ in range(steps):
        i = rng.randrange(N)
        j = rng.randrange(N)
        if i == j:
            continue
        if kind == 'null':
            continue
        if kind == 'bennati':  # fixed small exchange, no debt
            dlt = 1 if rng.random() < 0.5 else -1
            if m[i] - dlt >= 0 and m[j] + dlt >= 0:
                m[i] -= dlt
                m[j] += dlt
        if kind == 'dy':  # integer reshuffle of pooled money
            s = m[i] + m[j]
            x = rng.randrange(0, s + 1)
            m[i] = x
            m[j] = s - x
    return m

def ratio(m):
    mu = sum(m) / len(m)
    return (sum(x * x for x in m) / len(m)) / (mu * mu)

for k in ['null', 'bennati', 'dy']:
    m = run(k)
    print('[4] model=%-8s total conserved exactly: %s  (M2/mu^2=%.3f)' % (k, sum(m) == sum(init), ratio(m)))
print('    => exact conservation / exact-arithmetic checks accept the do-nothing model; the spec fixes no model, observable, or target.')

# (5) Monte Carlo observables are inherently approximate: statistical error vs 'zero approximation' requirement
lam = 0.5
N2 = 500
m = [1.0] * N2
for _ in range(150000):
    i = rng.randrange(N2)
    j = rng.randrange(N2)
    if i == j:
        continue
    e = rng.random()
    s = m[i] + m[j]
    m[i], m[j] = lam * m[i] + e * (1 - lam) * s, lam * m[j] + (1 - e) * (1 - lam) * s
r = ratio(m)
print('[5] MC lam=0.5 M2/mu^2 = %.4f vs exact 1.2500 (error %.4f != 0, nonzero statistical approximation)' % (r, abs(r - 1.25)))
