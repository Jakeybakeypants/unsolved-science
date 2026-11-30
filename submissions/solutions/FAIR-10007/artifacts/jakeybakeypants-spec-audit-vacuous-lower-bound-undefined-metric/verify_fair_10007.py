from fractions import Fraction as F
import random

# FAIR-10007: 'For any n, there is an algorithm that attains 1/(3n).'
# The statement never defines WHAT is attained (guarantee? approximation ratio? query count?).
# Under the only reading that makes '1/(3n)' a number for n agents (guaranteed fraction of
# own value, i.e. a proportionality-type guarantee), the classical Dubins-Spanier moving-knife
# algorithm guarantees >= 1/n >= 3 * (1/(3n)), so the claim is trivially true / vacuous and
# an exact_numeric_verifier would accept it with zero insight. Exact Fraction arithmetic below.

random.seed(7)

def make_val(m):
    w = [random.randint(0, 9) for _ in range(m)]
    if sum(w) == 0:
        w[0] = 1
    W = sum(w)
    return [F(x, W) for x in w]  # piecewise-constant density on [j, j+1]

def cum(v, x):
    tot = F(0)
    for j, d in enumerate(v):
        if x >= j + 1:
            tot += d
        elif x > j:
            tot += d * (x - j)
    return tot

def cut_point(v, pos, t):
    T = cum(v, pos) + t
    pref = F(0)
    for j, d in enumerate(v):
        after = pref + d
        if after >= T:
            return F(j) + (T - pref) / d
        pref = after
    return None

def dubins_spanier(vals, m):
    n = len(vals)
    remaining = list(range(n))
    pos = F(0)
    shares = {}
    for _ in range(n - 1):
        best = None
        for i in remaining:
            x = cut_point(vals[i], pos, F(1, n))
            if x is not None and (best is None or x < best[0]):
                best = (x, i)
        x, i = best
        shares[i] = cum(vals[i], x) - cum(vals[i], pos)
        remaining.remove(i)
        pos = x
    last = remaining[0]
    shares[last] = cum(vals[last], F(m)) - cum(vals[last], pos)
    return shares

m = 8
worst_ratio = None
checked = 0
for n in range(1, 13):
    for _ in range(30):
        vals = [make_val(m) for _ in range(n)]
        sh = dubins_spanier(vals, m)
        assert sum(1 for _ in sh) == n
        mn = min(sh.values())
        assert mn >= F(1, n), (n, mn)           # proportional guarantee, exact
        assert mn >= F(1, 3 * n)                # the 'open' target, trivially met
        r = mn / F(1, 3 * n)
        if worst_ratio is None or r < worst_ratio:
            worst_ratio = r
        checked += 1

print(f'instances checked (exact rational arithmetic): {checked}, n=1..12')
print(f'min over all instances of (min share)/(1/(3n)) = {worst_ratio} (>= 3 always)')
print('Every instance meets the claimed 1/(3n) target with a 3x margin using a 1948 textbook algorithm.')
print('=> As literally stated (attains = guarantees at least), the claim is vacuous; if it means something')
print('   else (query complexity / approximation ratio / envy-freeness) the statement does not say so.')
print('Also: a finite exact check for n<=12 cannot verify the universal quantifier "for any n".')
