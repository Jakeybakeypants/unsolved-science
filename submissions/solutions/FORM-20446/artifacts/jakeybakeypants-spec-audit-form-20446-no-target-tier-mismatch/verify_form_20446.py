from fractions import Fraction
from math import factorial

# Part A: a vacuous 'exact, zero-approximation' certificate of bounded index.
# p(z)=z^3-2z+5 has bounded index N=3 (l=1): derivatives of order >3 vanish identically.
def deriv(c):
    return [i * c[i] for i in range(1, len(c))] or [0]

def ev(c, x):
    r = Fraction(0)
    for a in reversed(c):
        r = r * x + a
    return r

p = [Fraction(5), Fraction(-2), Fraction(0), Fraction(1)]
ders = [p]
for _ in range(12):
    ders.append(deriv(ders[-1]))
N = 3
ok = True
for i in range(-20, 21):
    x = Fraction(i, 7)
    lhs = max(abs(ev(ders[j], x)) / factorial(j) for j in range(N + 1))
    for m in range(N + 1, 13):
        if abs(ev(ders[m], x)) / factorial(m) > lhs:
            ok = False
print('A: trivial polynomial exact certificate passes (N=3, l=1):', ok)
print('A: this is a fully exact check that targets no open problem in the source paper')

# Part B: a finite-sample 'exact numeric' check of a GLOBAL property is gameable.
# f=exp(z^2) has unbounded index, f^(k)=P_k(z)exp(z^2), P_{k+1}=P_k'+2zP_k.
def step(P):
    d = [i * P[i] for i in range(1, len(P))]
    t = [Fraction(0)] + [2 * a for a in P]
    n = max(len(d), len(t))
    d += [Fraction(0)] * (n - len(d))
    t += [Fraction(0)] * (n - len(t))
    return [a + b for a, b in zip(d, t)]

Ps = [[Fraction(1)]]
M = 30
for _ in range(M):
    Ps.append(step(Ps[-1]))

def holds(x, N=3):
    lhs = max(abs(ev(Ps[j], x)) / factorial(j) for j in range(N + 1))
    return all(abs(ev(Ps[m], x)) / factorial(m) <= lhs for m in range(N + 1, M + 1))

best = None
for r in [Fraction(1, 20), Fraction(1, 10), Fraction(1, 4), Fraction(1, 2), Fraction(1)]:
    pts = [r * Fraction(i, 20) for i in range(-20, 21)]
    if all(holds(x) for x in pts):
        best = r
print('B: largest sampled window radius where N=3 bounded-index inequality holds exactly:', best)
bad = Fraction(10)
print('B: same inequality at x=10 holds?', holds(bad))
assert not holds(bad)
print('B: an exact check on a finite grid certifies a claim that fails globally; the spec fixes no domain, l(z), N, or function')
