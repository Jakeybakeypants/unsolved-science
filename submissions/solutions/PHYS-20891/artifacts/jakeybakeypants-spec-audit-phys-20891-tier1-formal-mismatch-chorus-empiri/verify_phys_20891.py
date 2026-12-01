import math
from fractions import Fraction

# Stdlib-only demonstration (no numpy/scipy needed).
# PHYS-20891 asks what produces and controls the spatiotemporal structuring of
# magnetospheric chorus waves behind pulsating aurora. The source paper says this
# needs NEW MEASUREMENTS. The catalog nevertheless assigns tier1_formal /
# exact_numeric_verifier with the criterion 'Formal proof or exact
# algebraic/numeric verification with zero approximation'.


def exact_numeric_verifier(claim):
    """Faithful model of the stated criterion: exact rational equality, zero tolerance.
    The spec defines no target quantity, input schema, or physical observable, so
    any exact identity is accepted."""
    return Fraction(claim['lhs']) == Fraction(claim['rhs'])


# Two physically CONTRADICTORY answers to the open question, each submitted with a
# trivially true exact identity as its 'verification'.
claim_A = {
    'answer': 'chorus structuring is controlled by ULF-wave modulation of cold plasma density',
    'lhs': Fraction(1, 2) + Fraction(1, 3), 'rhs': Fraction(5, 6)}
claim_B = {
    'answer': 'chorus structuring is intrinsic nonlinear wave-particle self-organization, NOT ULF/density controlled',
    'lhs': Fraction(2, 4), 'rhs': Fraction(1, 2)}
claim_C = {'answer': 'no physics at all', 'lhs': Fraction(7), 'rhs': Fraction(14, 2)}

print('=== 1. Contradictory / empty claims all pass the exact verifier ===')
for c in (claim_A, claim_B, claim_C):
    ok = exact_numeric_verifier(c)
    print('PASS' if ok else 'FAIL', '|', c['answer'])
    assert ok

# 2. Even a 'real' exact physics calculation is unidentifiable w.r.t. the question.
# Non-relativistic cyclotron resonance energy E_R = B^2/(2 mu0 N) * (Oe/w) * (1 - w/Oe)^3
# (exact rational arithmetic, SI units with mu0 symbolic = 1 factor kept out).
# Free parameters (B, N, w/Oe) are not fixed by the spec, so every choice 'verifies'.
print()
print('=== 2. Exact calculation with free, unspecified parameters ===')


def E_R_over_mu0(B_nT, N_cc, w_over_Oe):
    B = Fraction(B_nT) * Fraction(1, 10**9)
    N = Fraction(N_cc) * 10**6
    x = Fraction(w_over_Oe)
    return B * B / (2 * N) * (1 / x) * (1 - x) ** 3


vals = []
for (B, N, x) in [(100, 1, Fraction(1, 10)), (100, 1, Fraction(1, 2)),
                  (100, 10, Fraction(1, 10)), (300, 1, Fraction(3, 10))]:
    v = E_R_over_mu0(B, N, x)
    # 'exact verification': value equals itself exactly, zero approximation
    ok = exact_numeric_verifier({'lhs': v, 'rhs': v})
    vals.append(float(v))
    print('B=%s nT N=%s cc w/Oe=%s -> exact rational E_R/mu0 = %s (%.3e) verified=%s' % (B, N, x, v, float(v), ok))
    assert ok
spread = max(vals) / min(vals)
print('spread of accepted E_R values across free parameters: %.1fx' % spread)
assert spread > 10

# 3. Contradictory hypotheses differ only in non-numeric narrative; the verifier
# output is bit-identical for them, so it carries zero information on the question.
print()
print('=== 3. Verifier cannot discriminate hypotheses ===')
res_A = exact_numeric_verifier(claim_A)
res_B = exact_numeric_verifier(claim_B)
print('verdict(A) == verdict(B):', res_A == res_B)
assert res_A == res_B

# 4. No Lean/Coq-formalizable statement exists: the question is empirical.
print()
print('=== 4. Tier mismatch ===')
print('Source title states the problem needs new measurements (empirical), yet tier=tier1_formal.')
print('Zero-approximation exact verification cannot settle a causal observational question.')
print('RESULT: spec admits vacuous passes; tier/adapter/criteria mismatch confirmed.')
