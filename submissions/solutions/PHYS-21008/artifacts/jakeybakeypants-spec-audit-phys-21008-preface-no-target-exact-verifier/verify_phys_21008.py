from fractions import Fraction
import random
import math

# Stdlib-only reproduction (no numpy needed).
# Models the stated criterion of PHYS-21008: 'exact algebraic/numeric verification
# with zero approximation' (tier1_formal / exact_numeric_verifier).
# The source is an editorial preface to the UPoN-2018 special issue. It states no
# theorem, no target quantity and no convention, so the verifier has nothing to check.

k_B = Fraction(1380649, 10**29)  # exact SI Boltzmann constant, J/K


def exact_verifier(claim):
    """Generic zero-approximation check: pass iff lhs == rhs as exact rationals."""
    lhs, rhs = claim['lhs'], claim['rhs']
    return isinstance(lhs, Fraction) and isinstance(rhs, Fraction) and lhs == rhs


T = Fraction(300)
R = Fraction(1000)
B = Fraction(10**6)

# 1. Convention conflation: one-sided PSD 4kTR vs two-sided PSD 2kTR.
# Both integrate to the same variance 4kTRB, so two incompatible 'S_V' values both verify.
S_one = 4 * k_B * T * R
S_two = 2 * k_B * T * R
var_one = S_one * B          # integral of one-sided PSD over [0, B]
var_two = S_two * (2 * B)    # integral of two-sided PSD over [-B, B]
claimA = {'lhs': var_one, 'rhs': 4 * k_B * T * R * B}
claimB = {'lhs': var_two, 'rhs': 4 * k_B * T * R * B}
print('S_V one-sided / two-sided =', S_one / S_two, '(incompatible values, same physics)')
print('claim A (S_V=4kTR) passes:', exact_verifier(claimA))
print('claim B (S_V=2kTR) passes:', exact_verifier(claimB))

# 2. Unrelated trivial identity passes too: the verifier is not tied to the paper.
n = 1000
claimC = {'lhs': Fraction(sum(range(1, n + 1))), 'rhs': Fraction(n * (n + 1), 2)}
print('unrelated identity sum(1..n)=n(n+1)/2 passes:', exact_verifier(claimC))

# 3. A tautology passes as well (empty content).
claimD = {'lhs': Fraction(7, 3), 'rhs': Fraction(7, 3)}
print('tautology passes:', exact_verifier(claimD))

# 4. Any genuine empirical noise claim fails under zero approximation.
rng = random.Random(0)
N = 10000
xs = [rng.gauss(0.0, 1.0) for _ in range(N)]
m = sum(xs) / N
var_hat = sum((x - m) ** 2 for x in xs) / (N - 1)
claimE = {'lhs': Fraction(var_hat), 'rhs': Fraction(1)}
err = abs(var_hat - 1.0)
print('empirical variance of unit white noise = %.6f, |err| = %.3e' % (var_hat, err))
print('empirical noise claim passes zero-approximation check:', exact_verifier(claimE))
print('expected statistical scale 1/sqrt(N/2) = %.3e' % (1 / math.sqrt(N / 2)))

assert exact_verifier(claimA) and exact_verifier(claimB)
assert S_one / S_two == 2
assert exact_verifier(claimC) and exact_verifier(claimD)
assert not exact_verifier(claimE)
print('RESULT: the criterion accepts content-free or convention-ambiguous exact identities '
      'and rejects every real stochastic-noise claim. No target quantity is identifiable.')
