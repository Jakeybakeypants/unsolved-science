from fractions import Fraction as F
from math import isqrt

# PHYS-20899 audit: the spec names no claim, so a verifier following its
# criteria text ('exact algebraic/numeric verification with zero approximation')
# accepts any exact identity, whatever it says about the open problem.

def exact_r(p):
    x, y, z = p
    r2 = x * x + y * y + z * z
    r = isqrt(r2)
    assert r * r == r2, 'need a Pythagorean point so r is rational'
    return F(r), F(r2)

def trace_hess_inv_r(p):
    # trace of d_i d_j (1/r) = sum_i (3 x_i^2 - r^2)/r^5, computed exactly
    r, r2 = exact_r(p)
    return sum((3 * F(c) ** 2 - r2) for c in p) / r ** 5

def ham_constraint_residual(p, M, eps=F(0)):
    # Time-symmetric slice (K_ij=0), conformally flat metric psi^4 delta.
    # The Hamiltonian constraint reduces to R3 = -8 psi^-5 lap(psi) = 0.
    # psi = 1 + M/(2r) + eps*r, with lap(1/r)=trace above and lap(r)=2/r.
    r, _ = exact_r(p)
    psi = 1 + M / (2 * r) + eps * r
    lap = (M / 2) * trace_hess_inv_r(p) + eps * 2 / r
    return -8 * lap / psi ** 5

def mock_verifier(claim_text, residuals):
    """Implements the catalog criterion literally: accept iff every residual
    is an exact Fraction equal to zero. The claim text is never consulted."""
    ok = all(isinstance(r, F) and r == 0 for r in residuals)
    return ok

pts = [(3, 4, 12), (2, 3, 6), (1, 4, 8), (6, 17, 6)]
M = F(7, 3)

# A: genuine exact GR check (Schwarzschild initial data satisfies H=0)
resA = [ham_constraint_residual(p, M) for p in pts]
print('A Schwarzschild constraint residuals:', [str(r) for r in resA])
print('A accepted:', mock_verifier('Schwarzschild slice satisfies H=0', resA))

# B: a vacuous exact identity
resB = [F(1, 3) + F(2, 3) - 1]
print('B accepted (1/3+2/3=1):', mock_verifier('arithmetic', resB))

# C: opposite answers to the title question, same vacuous evidence
yes = mock_verifier('Unsolved problems STILL EXIST in the Hamiltonian formulation of GR', resB)
no = mock_verifier('NO unsolved problems remain in the Hamiltonian formulation of GR', resB)
print('C claim "problems exist" accepted:', yes)
print('C claim "no problems remain" accepted:', no)
assert yes and no  # contradictory claims both pass

# D: negative control - the verifier only checks arithmetic truth of what was submitted
resD = [ham_constraint_residual(p, M, eps=F(1, 10)) for p in pts]
print('D perturbed-data residual[0]:', resD[0], ' accepted:', mock_verifier('perturbed', resD))

assert mock_verifier('x', resA) and mock_verifier('x', resB) and not mock_verifier('x', resD)
print('RESULT: exact zero-residual criterion is claim-independent; trivially true or unrelated exact identities satisfy it, and contradictory answers to the title question both pass.')
print('Also: tier1_formal (Lean/Coq) is paired with exact_numeric_verifier, and verifier_repo is verifiers/pending/phys-20899 (no verifier exists).')
