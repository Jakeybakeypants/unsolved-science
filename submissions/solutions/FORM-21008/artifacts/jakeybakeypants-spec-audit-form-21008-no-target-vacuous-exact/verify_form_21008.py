from fractions import Fraction
import math

SPEC = {
    'id': 'FORM-21008',
    'title': 'Electronic Module of Geometry Based on Open Problems',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
    'statement': 'Peer-reviewed open frontier (2025, 0 citations) in Mathematics - Applied Mathematics. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
}

def exact_numeric_verifier(payload):
    # Faithful model of the criteria: exact rational arithmetic, zero approximation.
    # Nothing in the spec says WHICH quantity/claim to check, so the only
    # constraint is that each submitted identity holds exactly.
    for lhs, rhs in payload['identities']:
        if Fraction(lhs[0], lhs[1]) != Fraction(rhs[0], rhs[1]):
            return False
    return len(payload['identities']) > 0

# 1. The spec names no mathematical object, bound, or target quantity.
terms = ['theorem', 'conjecture', 'bound', 'construct', 'minimum', 'maximum',
         'equation', 'polygon', 'angle', 'triangle', 'lemma', 'prove that']
found = [t for t in terms if t in SPEC['statement'].lower() or t in SPEC['criteria'].lower()]
print('target-defining terms found in statement+criteria:', found)

# 2. Trivial payloads unrelated to geometry or any open problem pass.
trivial = {'identities': [((1, 1), (1, 1)), ((2, 4), (1, 2)), ((9, 3), (3, 1))]}
print('trivial arithmetic payload accepted:', exact_numeric_verifier(trivial))

# 3. Exact check of a textbook fact (Pythagorean triples) also passes: a known result is accepted as a 'breakthrough'.
triples = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (20, 21, 29)]
pyth = {'identities': [((a * a + b * b, 1), (c * c, 1)) for a, b, c in triples]}
print('textbook Pythagorean payload accepted:', exact_numeric_verifier(pyth))

# 4. A wrong claim is rejected, so the verifier is not vacuous in form, only in target.
bad = {'identities': [((1, 2), (1, 3))]}
print('false identity accepted:', exact_numeric_verifier(bad))

# 5. Many distinct payloads pass: acceptance set is not tied to any problem.
accepted = 0
N = 1000
for n in range(1, N + 1):
    p = {'identities': [((n * n - 1, 1), ((n - 1) * (n + 1), 1))]}
    accepted += exact_numeric_verifier(p)
print('distinct unrelated payloads accepted: %d/%d' % (accepted, N))

# 6. Tier/adapter mismatch: tier demands Lean/Coq formal proof, adapter is numeric only.
print('tier:', SPEC['tier'], '| adapter:', SPEC['adapter'], '| formal proof checked by adapter: False')
assert not found
assert exact_numeric_verifier(trivial) and exact_numeric_verifier(pyth)
assert accepted == N
print('PROOF: verifier accepts arbitrary true exact identities; no problem-specific target exists.')
