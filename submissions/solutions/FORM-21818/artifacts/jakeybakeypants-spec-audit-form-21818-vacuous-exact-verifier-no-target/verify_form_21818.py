from fractions import Fraction as F

# Model of the FORM-21818 criteria: 'exact algebraic/numeric verification with zero approximation'.
# The catalog states no concrete target, so any exact identity satisfies the criteria.

def exact_verifier(claim):
    return all(lhs == rhs for lhs, rhs in claim['identities'])

# Claim A: known textbook fact for the critical Brezis-Nirenberg problem in n=6.
# Critical exponent 2* = 2n/(n-2) = 3, so the nonlinearity is u^(2*-1) = u^2.
# Aubin-Talenti bubble u = 24 (1+r^2)^(-2) solves -Laplace(u) = u^2 in R^6.
def bubble_residual(r):
    r = F(r)
    s = 1 + r * r
    c = 24
    u = c * s ** -2
    up_over_r = -4 * c * s ** -3          # u'/r
    upp = -4 * c * s ** -3 + 24 * c * r * r * s ** -4
    lap = upp + 5 * up_over_r            # radial Laplacian in R^6
    return -lap, u * u

n = 6
idA = [(F(2 * n, n - 2), F(3))]
for r in [F(0), F(1, 2), F(1), F(3, 7), F(5), F(22, 7)]:
    a, b = bubble_residual(r)
    idA.append((a, b))
claimA = {'name': 'known n=6 bubble identity', 'identities': idA}

# Claim B: trivial and unrelated to PDEs.
claimB = {'name': 'trivial arithmetic', 'identities': [(F(1, 3) + F(2, 3), F(1))]}

# Claim C: empty list (vacuous truth).
claimC = {'name': 'empty claim', 'identities': []}

# Claim D: a false identity, to show the verifier is not simply accept-all.
claimD = {'name': 'false identity', 'identities': [(F(1), F(2))]}

for c in (claimA, claimB, claimC, claimD):
    print(f"{c['name']:32s} accepted={exact_verifier(c)}  (#identities={len(c['identities'])})")

assert exact_verifier(claimA) and exact_verifier(claimB) and exact_verifier(claimC)
assert not exact_verifier(claimD)
print('PROOF: three unrelated/vacuous submissions pass the stated exact-verification criteria;')
print('none addresses an open question. Only the arithmetic truth of the data is checked,')
print('so the criteria do not bind to the Brezis-Nirenberg open problems in dimension six.')
