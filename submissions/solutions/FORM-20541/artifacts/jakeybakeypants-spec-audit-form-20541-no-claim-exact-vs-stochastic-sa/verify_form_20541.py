import math
import random
from fractions import Fraction

# Pure stdlib (no numpy) so it runs anywhere.
# FORM-20541: 'Adaptive Constant-Step Stochastic Approximation'.
# Spec: tier1_formal + exact_numeric_verifier, 'zero approximation'.
# The statement contains no concrete claim, no step-size rule, no noise model and no metric.

# ---- Part 1: exact rational arithmetic on the noiseless toy instance ----
theta = Fraction(3)
x0 = Fraction(0)

def exact_iterates(alpha, n):
    x = x0
    for _ in range(n):
        x = x - alpha * (x - theta)
    return x

alpha_small = Fraction(1, 10)
res = [exact_iterates(alpha_small, n) for n in (10, 50, 200)]
print('Part1a: alpha=1/10, exact error x_n-theta at n=10,50,200:')
for n, r in zip((10, 50, 200), res):
    err = r - theta
    assert err != 0
    print('  n=%d err nonzero rational = -3*(9/10)^n ; float=%.3e' % (n, float(err)))
print('  => zero-approximation exact check can never certify convergence of constant-step SA')

r1 = exact_iterates(Fraction(1), 1)
print('Part1b: alpha=1 (unconstrained step) gives x_1 =', r1, '== theta:', r1 == theta)
assert r1 == theta
print('  => a trivial deterministic instance passes the exact check with error exactly 0')

# ---- Part 2: stochastic instance, fixed-seed cherry picking ----
alpha = 0.1
sigma = 1.0
th = 3.0
steps = 100

def run(seed):
    rng = random.Random(seed)
    x = 10.0
    for _ in range(steps):
        x = x - alpha * ((x - th) + sigma * rng.gauss(0.0, 1.0))
    return x - th

N = 5000
errs = [run(s) for s in range(N)]
abs_errs = [abs(e) for e in errs]
mean_sq = sum(e * e for e in errs) / N
theory = alpha * sigma ** 2 / (2 - alpha)
best_seed = min(range(N), key=lambda s: abs_errs[s])
median = sorted(abs_errs)[N // 2]
print('Part2: constant-step SA, alpha=%.2f sigma=%.1f, %d steps, %d seeds' % (alpha, sigma, steps, N))
print('  empirical E[err^2]=%.4f  theory stationary var=%.4f (std %.3f)' % (mean_sq, theory, math.sqrt(theory)))
print('  median |err| over seeds = %.4f' % median)
print('  best seed %d has |err| = %.2e' % (best_seed, abs_errs[best_seed]))
assert abs_errs[best_seed] < 1e-2
assert median > 0.05
assert abs(mean_sq - theory) / theory < 0.15
print('  => a single fixed-seed run can be picked to look ~%.0fx more accurate than the typical run;' % (median / max(abs_errs[best_seed], 1e-12)))
print('     the true constant-step limit is a nonzero stationary variance O(alpha), not exact convergence')
print('VERDICT: spec has no concrete claim; exact verifier is incompatible with stochastic SA; trivially gameable')
