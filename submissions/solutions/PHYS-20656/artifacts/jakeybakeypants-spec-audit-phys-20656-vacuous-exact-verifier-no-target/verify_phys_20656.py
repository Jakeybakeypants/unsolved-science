import math
from fractions import Fraction

# PHYS-20656 is a 2013 Frontiers in Chemistry perspective ('grand challenges in
# theoretical and computational chemistry'). It states no single formal problem.
# Its verification block says: tier1_formal / exact_numeric_verifier /
# 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero
# approximation'. The verifier repo is 'pending', so the only operative spec is
# that sentence. We model that sentence literally: accept iff lhs == rhs exactly.

def exact_numeric_verifier(lhs, rhs):
    return lhs == rhs

results = {}

# 1. Vacuous submission: no link to any challenge in the paper is required.
results['trivial_1_plus_1'] = exact_numeric_verifier(Fraction(1) + Fraction(1), Fraction(2))

# 2. Stat-mech flavoured but irrelevant identity (finite geometric partition
#    function of an equally spaced ladder), exact over the rationals.
q = Fraction(1, 3)
N = 40
Z_sum = sum(q ** n for n in range(N + 1))
Z_closed = (1 - q ** (N + 1)) / (1 - q)
results['irrelevant_partition_identity'] = exact_numeric_verifier(Z_sum, Z_closed)

# 3. No reference target: two contradictory 'H2 ground-state energy' claims
#    both pass, because the criteria contain no ground truth, only a
#    self-consistency check of whatever the submitter supplies.
claim_a = Fraction(-11745, 10000)
claim_b = Fraction(-1)
results['claim_A_H2_E=-1.1745'] = exact_numeric_verifier(claim_a, claim_a)
results['claim_B_H2_E=-1.0'] = exact_numeric_verifier(claim_b, claim_b)
assert claim_a != claim_b

# 4. 'Zero approximation' is undefined for the physics. Floats vs rationals
#    give opposite verdicts on the same identity; the spec does not say
#    which number system or tolerance applies.
float_exact = (0.1 + 0.2 == 0.3)
float_tol = math.isclose(0.1 + 0.2, 0.3, rel_tol=1e-9)
rational_exact = (Fraction(1, 10) + Fraction(2, 10) == Fraction(3, 10))
results['float_exact_0.1+0.2==0.3'] = float_exact
results['float_with_tol'] = float_tol
results['rational_exact'] = rational_exact

# 5. Real computational-chemistry quantities (e.g. Born-Oppenheimer energies of
#    molecules beyond H) are not rational and have no closed form, so
#    exact zero-approximation verification is unsatisfiable for them. A
#    solver must instead redefine the task into a toy problem.
#    Only the hydrogen-atom levels -1/(2n^2) are exactly checkable.
E = [Fraction(-1, 2 * n * n) for n in range(1, 6)]
results['hydrogen_levels_rational'] = all(isinstance(e, Fraction) for e in E)

for k, v in results.items():
    print(f'{k:36s} -> {v}')

assert results['trivial_1_plus_1']
assert results['irrelevant_partition_identity']
assert results['claim_A_H2_E=-1.1745'] and results['claim_B_H2_E=-1.0']
assert (not float_exact) and float_tol and rational_exact
print('PROOF: the exact_numeric_verifier as specified accepts trivial, irrelevant, and mutually contradictory claims; no problem-specific target exists.')
