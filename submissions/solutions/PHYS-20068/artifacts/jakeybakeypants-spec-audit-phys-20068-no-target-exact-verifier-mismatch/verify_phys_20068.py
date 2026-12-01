import math
from fractions import Fraction


def slope(xs, ys):
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    syy = sum((y - my) ** 2 for y in ys)
    b = sxy / sxx
    r2 = sxy * sxy / (sxx * syy)
    return b, r2


def borel_logp(s, sigma):
    # Borel distribution: total avalanche size of a Poisson branching process, branching ratio sigma
    return -sigma * s + (s - 1) * math.log(sigma * s) - math.lgamma(s + 1)


print('PHYS-20068 spec audit: tier1_formal / exact_numeric_verifier vs an empirical review topic')
print()

# Part 1: exact arithmetic check that passes 'zero approximation' yet has no link to any brain data
mean_offspring = Fraction(1, 2) * 2
print('Part 1: exact check, binary branching with p=1/2 has mean offspring =', mean_offspring, '(exactly critical)')
total = Fraction(0)
for n in range(0, 60):
    cat = math.comb(2 * n, n) // (n + 1)
    total += Fraction(cat, 2 ** (2 * n + 1))
print('   exact partial sum of total-progeny law, 60 terms, is a Fraction < 1:', total < 1)
print('   This passes the literal criterion (exact, zero approximation, reproducible).')
print('   It makes no claim about neural data, avalanches, or any open problem in the source paper.')
print()

# Part 2: a clearly SUBcritical branching process gives a power law over the fit window
sig_list = [1.0, 0.9, 0.8]
ss = list(range(1, 21))
print('Part 2: exponent from log-log fit of exact Borel pmf on s=1 to 20')
fits = {}
for sg in sig_list:
    xs = [math.log(s) for s in ss]
    ys = [borel_logp(s, sg) for s in ss]
    b, r2 = slope(xs, ys)
    fits[sg] = (b, r2)
    print('   sigma=%.2f  exponent=%.3f  R^2=%.4f' % (sg, -b, r2))
sub_ok = all(fits[s][1] > 0.99 for s in (0.9, 0.8))
print('   subcritical sigma=0.9 and 0.8 both look like power laws (R^2>0.99):', sub_ok)
print('   An exponent-and-R^2 style check cannot separate critical from non-critical.')
print()

# Part 3: scale mixture of purely exponential (non-critical) avalanche laws gives exponent 1
a, b_hi = 1e-5, 1.0
L = math.log(b_hi / a)


def mix_p(s):
    return (math.exp(-a * s) - math.exp(-b_hi * s)) / (s * L)


grid = []
s = 5.0
while s < 2000:
    grid.append(s)
    s *= 1.15
xs = [math.log(v) for v in grid]
ys = [math.log(mix_p(v)) for v in grid]
b, r2 = slope(xs, ys)
print('Part 3: log-uniform mixture of exponential laws (no criticality in any component)')
print('   fitted exponent=%.3f  R^2=%.5f  decades spanned=%.2f' % (-b, r2, math.log10(grid[-1] / grid[0])))
print('   Pure power law over more than 2 decades from non-critical parts:', r2 > 0.99 and grid[-1] / grid[0] > 100)
print()
print('CONCLUSION: the tier/adapter pair demands exact proofs, but the source topic (brain criticality beyond avalanches) is empirical and has no formal target statement.')
print('A verifier can only accept unrelated exact identities (Part 1), or fits that cannot identify criticality (Parts 2 and 3).')
