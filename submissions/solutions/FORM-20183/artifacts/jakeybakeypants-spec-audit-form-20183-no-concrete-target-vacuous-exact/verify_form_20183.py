import json
import math

# FORM-20183 spec: tier1_formal + exact_numeric_verifier, criteria demand
# 'formal proof or exact algebraic/numeric verification with zero approximation'.
# The statement names NO concrete target (no theorem, constant, or inequality),
# so any trivially true exact identity satisfies the criteria as written.

spec = {
    'id': 'FORM-20183',
    'title': 'Constructive field theory and applications: Perspectives and open problems',
    'statement': 'Peer-reviewed open frontier (2000, 24 citations) in Mathematics > Analysis & PDEs. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
}

# 1. Does the statement contain any concrete mathematical object?
concrete_markers = ['theorem', 'conjecture', 'prove that', 'for all', 'there exists',
                    'constant', 'inequality', 'bound', 'equation', 'Hamiltonian',
                    'phi^4', 'Euclidean', 'measure', 'existence', 'mass gap']
found = [m for m in concrete_markers if m.lower() in spec['statement'].lower()]
print('concrete markers in statement:', found)
assert found == []

# 2. A generic verifier that checks only 'exact, zero approximation'
#    accepts any payload whose claimed identity holds exactly.
from fractions import Fraction

def exact_numeric_verifier(payload):
    lhs = Fraction(payload['lhs'])
    rhs = Fraction(payload['rhs'])
    return lhs == rhs  # zero approximation; no link to problem content

trivial = {'claim': '1/2 + 1/3 = 5/6', 'lhs': '5/6', 'rhs': '5/6'}
print('trivial payload accepted:', exact_numeric_verifier(trivial))
assert exact_numeric_verifier(trivial)

# 3. Payload is unrelated to constructive field theory yet passes.
unrelated = {'claim': 'sum_{k=1}^{10} k = 55', 'lhs': str(sum(range(1, 11))), 'rhs': '55'}
print('unrelated payload accepted:', exact_numeric_verifier(unrelated))
assert exact_numeric_verifier(unrelated)

# 4. Also: the open-problem content (2000 perspectives paper on constructive QFT,
#    e.g. existence of interacting 4D QFT) is not finitely exact-checkable;
#    tier/adapter mismatch: numeric adapter cannot certify an analysis existence claim.
print('problem is existence-type in analysis; exact_numeric adapter has no target quantity')
print(json.dumps({'problem': spec['id'], 'unidentified_target': True, 'vacuous_pass': True}))
