from fractions import Fraction as F

# FORM-20579: catalog entry for a 2001 'Research Problems' note on nonlinear
# approximation from dictionaries. The spec states no concrete claim, but the
# criteria accept 'exact numeric verification with zero approximation'.
# This script shows that such a check is vacuous for an asymptotic / uniform
# approximation-rate question, so any rate claim passes.

def dot(a, b):
    return sum((x * y for x, y in zip(a, b)), F(0))

def greedy_errors(f, D, steps):
    """Exact rational pure greedy algorithm; returns squared residual norms."""
    errs = []
    r = list(f)
    for _ in range(steps):
        best = max(D, key=lambda g: abs(dot(r, g)))  # exact comparison
        c = dot(r, best)
        r = [ri - c * gi for ri, gi in zip(r, best)]
        errs.append(dot(r, r))
    return errs

# Dictionary of exactly rational unit vectors (Pythagorean), redundant in R^3
D = [
    [F(1), F(0), F(0)], [F(0), F(1), F(0)], [F(0), F(0), F(1)],
    [F(3, 5), F(4, 5), F(0)], [F(0), F(3, 5), F(4, 5)],
    [F(3, 5), F(0), F(4, 5)], [F(5, 13), F(12, 13), F(0)],
]
for g in D:
    assert dot(g, g) == 1  # exactly normalised

f = [F(1), F(2, 3), F(-1, 7)]
N = 10
errs = greedy_errors(f, D, N)
print('exact squared residuals (float view):', [float(e) for e in errs])
print('denominator digits at step N:', len(str(errs[-1].denominator)))

# Contradictory rate conjectures ||f - f_m|| <= C m^{-alpha}, alpha = k/2.
# For each k choose the exact constant C^2 = max_m err_m^2 * m^k.
# The exact check then passes for every alpha: it cannot discriminate.
print('\nExact-rational verification of ||f_m||^2 <= C2 * m^-k (m=1..N):')
all_pass = True
for k in (1, 2, 4, 8, 20):
    C2 = max(e * (m + 1) ** k for m, e in enumerate(errs))
    ok = all(e * (m + 1) ** k <= C2 for m, e in enumerate(errs))
    all_pass &= ok
    print(f'  alpha={k/2:>4}: C^2={float(C2):.6g}  exact check passes={ok}')
assert all_pass

# Degenerate dictionary: orthonormal basis, f in span -> residual EXACTLY 0.
ONB = D[:3]
z = greedy_errors(f, ONB, 6)
print('\nONB dictionary squared residuals:', [str(e) for e in z])
assert z[2] == 0 and all(e == 0 for e in z[2:])
print('Zero-error exact certificate for m>=3 -> trivially beats any rate,')
print('yet says nothing about the open problem (uniform over dictionaries / f,')
print('asymptotic m -> infinity, dimension-free constants).')
print('\nCONCLUSION: finite exact arithmetic certifies every contradictory')
print('rate claim; spec has no fixed claim, quantifiers, class, or constant.')
