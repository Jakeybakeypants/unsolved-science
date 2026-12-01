from fractions import Fraction
import json

SPEC = {
    'id': 'FORM-21736',
    'title': 'Unsolved Problems in Intelligent Technology',
    'statement': 'Peer-reviewed open frontier (1998, 0 citations) in Computer Science > Artificial Intelligence & Machine Learning. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
}

# 1. Does the statement define any checkable mathematical object?
stmt = SPEC['statement']
objects = ['theorem', 'conjecture', 'bound', 'function', 'graph', 'algorithm', 'dataset', 'metric', 'matrix', 'target value', 'instance', 'input', 'output']
found = [w for w in objects if w in stmt.lower()]
print('mathematical objects named in statement:', found)
assert found == []

# 2. Generic exact-numeric check as the criteria describe it (zero approximation,
#    no reference value). This is a stand-in for the pending verifier, which is not public.
def exact_check(payload):
    lhs = Fraction(payload['lhs'])
    rhs = Fraction(payload['rhs'])
    return lhs == rhs

trivial_claims = [
    {'lhs': '1/2', 'rhs': '2/4'},
    {'lhs': '7', 'rhs': '7'},
    {'lhs': '0', 'rhs': '0'},
]
results = [exact_check(c) for c in trivial_claims]
print('trivial exact claims accepted:', results)
assert all(results)

# 3. No reference answer exists, so the number of accepted submissions is unbounded.
accepted = sum(exact_check({'lhs': str(Fraction(k, k)), 'rhs': '1'}) for k in range(1, 100001))
print('distinct vacuous submissions accepted out of 100000:', accepted)
assert accepted == 100000

# 4. Tier/adapter mismatch: criteria allow Lean/Coq proofs, adapter consumes numeric payloads only.
proof_payload = {'proof_file': 'artifacts/proof.lean'}
try:
    exact_check(proof_payload)
    print('proof payload handled')
except KeyError as e:
    print('formal-proof payload rejected by exact_numeric_verifier, missing key', e)

print(json.dumps({'problem': SPEC['id'], 'concrete_target': False, 'vacuous_accept_rate': accepted / 100000}))
