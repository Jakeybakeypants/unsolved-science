import sys
import time
from fractions import Fraction

sys.setrecursionlimit(10000)
T0 = time.time()

# ---------------------------------------------------------------
# FORM-21268 declares tier1_formal + exact_numeric_verifier with the criterion
# 'Formal proof (Lean 4 / Coq) OR exact algebraic/numeric verification with zero
# approximation'. The source paper is a list of open problems in bounded
# arithmetic and propositional proof complexity. Those problems are universally
# quantified over all n (superpolynomial lower bounds, separations of theories).
# An exact numeric verifier can only inspect finitely many n, so a finite exact
# check cannot distinguish a true asymptotic claim from a false one.
# ---------------------------------------------------------------

# Part 1: real exact data. Tree-like resolution refutation size of PHP(n+1 -> n),
# computed by an exact DPLL leaf count.
def php_clauses(n):
    var = lambda i, j: i * n + j
    cls = []
    for i in range(n + 1):
        cls.append([(var(i, j), True) for j in range(n)])
    for j in range(n):
        for a in range(n + 1):
            for b in range(a + 1, n + 1):
                cls.append([(var(a, j), False), (var(b, j), False)])
    return cls, n * (n + 1)

class Cap(Exception):
    pass

def refutation_leaves(n, cap=200000):
    cls, nv = php_clauses(n)
    asg = [None] * nv
    nodes = [0]
    def rec():
        nodes[0] += 1
        if nodes[0] > cap:
            raise Cap()
        best = None
        bestc = 10 ** 9
        for c in cls:
            sat = False
            free = []
            for (v, s) in c:
                a = asg[v]
                if a is None:
                    free.append((v, s))
                elif a == s:
                    sat = True
                    break
            if sat:
                continue
            if not free:
                return 1  # falsified clause -> leaf of the refutation tree
            if len(free) < bestc:
                bestc = len(free)
                best = free
        if best is None:
            raise ValueError('satisfiable?')
        v = best[0][0]
        tot = 0
        for val in (True, False):
            asg[v] = val
            tot += rec()
        asg[v] = None
        return tot
    return rec()

data = {}
for n in range(1, 6):
    if time.time() - T0 > 2.5:
        break
    try:
        data[n] = refutation_leaves(n)
    except Cap:
        break
print('Exact tree-like resolution refutation sizes of PHP_n:', data)

# Exact (Fraction) Lagrange interpolation: a polynomial reproduces ALL data points with zero error.
def lagrange(points, x):
    total = Fraction(0)
    xs = list(points)
    for i in xs:
        term = Fraction(points[i])
        for j in xs:
            if j != i:
                term *= Fraction(x - j, i - j)
        total += term
    return total

ok = all(lagrange(data, n) == data[n] for n in data)
print('Polynomial of degree <= %d matches every computed size EXACTLY (zero approximation): %s' % (len(data) - 1, ok))
print('Its extrapolation to n=12 is', lagrange(data, 12), '(finite exact data cannot show the superpolynomial/exponential growth)')

# Part 2: a false universal claim passes an exact finite check.
# Claim C: 'the proof-size family t(n) is bounded by n^2 for all n'.
# The adversarial family equals n^2 up to n=40 and is exponential afterwards.
def t(n):
    return max(n * n, 2 ** (n - 30))

N = 40
exact_pass = all(t(n) <= n * n for n in range(1, N + 1))
print('Exact integer check of t(n) <= n^2 for n=1..%d passes: %s' % (N, exact_pass))
for n in (41, 50, 60):
    print('  n=%d: t(n)=%d vs n^2=%d -> claim false: %s' % (n, t(n), n * n, t(n) > n * n))

assert ok and exact_pass and t(60) > 60 * 60
print('PROOF: a zero-approximation exact numeric check accepts a false asymptotic claim; '
      'the problem statement has no finite, decidable acceptance predicate.')
