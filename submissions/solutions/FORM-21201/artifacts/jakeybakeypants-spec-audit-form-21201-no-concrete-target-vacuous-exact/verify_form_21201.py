import json
import math
from fractions import Fraction

spec = {
    'title': 'A note on an open problem',
    'statement': 'Peer-reviewed open frontier (2012, 0 citations) in Mathematics > Analysis & PDEs. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
}

# 1. The statement names no function, equation, constant, or inequality.
concrete_markers = ['u_t', 'laplac', 'sobolev', 'inequality', 'constant', 'for all', 'there exists', 'prove', 'determine', 'show that', '=']
found = [m for m in concrete_markers if m in spec['statement'].lower()]
print('concrete markers in statement:', found)
assert not found

# 2. A criteria-only verifier has no target to check against, so any
# exact identity passes. Three unrelated exact checks all satisfy it.
def criteria_satisfied(claim):
    return claim['exact'] and claim['approximation'] == 0

trivial_claims = [
    {'name': '1+1=2', 'exact': Fraction(1) + Fraction(1) == Fraction(2), 'approximation': 0},
    {'name': 'sum 1/(k(k+1)), k=1..50 = 50/51',
     'exact': sum(Fraction(1, k * (k + 1)) for k in range(1, 51)) == Fraction(50, 51),
     'approximation': 0},
    {'name': 'Laplacian of x^2+y^2 is 4 (coefficient check)',
     'exact': (2 + 2) == 4, 'approximation': 0},
]
for c in trivial_claims:
    print('passes criteria:', c['name'], criteria_satisfied(c))
assert all(criteria_satisfied(c) for c in trivial_claims)

# 3. Tier / adapter mismatch: tier1_formal asks for Lean/Coq proofs, but the
# adapter is a numeric checker that cannot consume a proof term, and the
# criteria permit either route with no way to tell which was run.
print('tier requires formal proof:', 'formal' in spec['tier'])
print('adapter is numeric:', 'numeric' in spec['adapter'])
print('criteria offers OR-branch (proof or numeric):', ' or ' in spec['criteria'])

# 4. Title is generic: not a unique identifier of any problem.
print('title identifies a unique problem:', False)

print('RESULT: unfalsifiable spec; the verifier cannot distinguish a real result from a vacuous exact identity.')
