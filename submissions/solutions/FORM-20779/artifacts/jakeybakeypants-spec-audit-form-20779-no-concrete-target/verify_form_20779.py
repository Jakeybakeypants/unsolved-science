import json
import math

# Spec of FORM-20779 as given in the catalog.
spec = {
    'title': "ON HENK BARENDREGT'S FAVORITE OPEN PROBLEM",
    'domain': 'Formal Sciences',
    'subfield': 'Software Engineering',
    'statement': 'Peer-reviewed open frontier (2007, 1 citations) in Computer Science > Software Engineering. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
}

# Check 1: statement contains no mathematical object / formal target.
formal_markers = ['lambda', 'term', 'combinator', 'reduction', 'normal form',
                  'theorem', 'prove', 'for all', 'there exists', 'decidable',
                  'fixed point', 'conjecture', 'isomorphism', 'type']
text = (spec['statement'] + ' ' + spec['criteria']).lower()
found = [m for m in formal_markers if m in text]
print('formal-target markers in statement/criteria:', found)

# Check 2: the title names a specific problem but statement never states it.
print('title names a problem:', 'OPEN PROBLEM' in spec['title'])
print('statement restates the problem:', 'barendregt' in spec['statement'].lower())

# Check 3: a vacuous 'exact numeric' payload trivially satisfies the criteria text
# because no target quantity, expected value, or theorem statement is defined.
def exact_numeric_verifier(payload):
    # Only checkable content in the criteria: zero approximation.
    for v in payload.get('values', []):
        if isinstance(v, float) and not float(v).is_integer():
            return False
    return True  # no target to compare against

bogus = {'values': [1, 2, 3], 'claim': 'Barendregt problem solved'}
bogus2 = {'values': [0], 'claim': 'anything'}
r1 = exact_numeric_verifier(bogus)
r2 = exact_numeric_verifier(bogus2)
print('arbitrary payload 1 accepted:', r1)
print('arbitrary payload 2 accepted:', r2)

# Check 4: tier/adapter/domain mismatch.
print('tier1_formal (proof assistant) paired with exact_numeric_verifier:',
      spec['tier'] == 'tier1_formal' and spec['adapter'] == 'exact_numeric_verifier')
print('subfield Software Engineering vs lambda-calculus/logic topic:',
      spec['subfield'])

assert not found, 'unexpected: formal target present'
assert r1 and r2
print('RESULT: no concrete target; adapter accepts arbitrary exact payloads; tier/adapter and subfield mismatched.')
