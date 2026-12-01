import json
from fractions import Fraction

spec = {
    'title': 'Further investigation "On an open problem of Zhang and Xu"',
    'statement': 'Peer-reviewed open frontier (2017, 0 citations) in Mathematics > Analysis & PDEs. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
}

# 1) Statement contains no mathematical claim: no quantifiers, objects, or targets.
math_markers = ['for all', 'there exists', 'prove', 'show that', 'function', 'inequality', 'bound', 'equation', 'conjecture', '=', '<', '>=', 'sequence']
stmt = spec['statement'].lower()
found = [m for m in math_markers if m in stmt]
print('math markers in statement:', found)
assert found == []

# 2) Verifier criteria have no input schema or target predicate: any exact rational
# computation passes an 'exact numeric verification with zero approximation' check.
def naive_exact_verifier(payload):
    # Everything the criteria specify: exactness (Fractions), no approximation.
    x = Fraction(payload['num'], payload['den'])
    return isinstance(x, Fraction)

trivial_payloads = [
    {'num': 1, 'den': 1},
    {'num': 0, 'den': 7},
    {'num': 22, 'den': 7},
]
results = [naive_exact_verifier(p) for p in trivial_payloads]
print('arbitrary exact payloads accepted:', results)
assert all(results)

# 3) Tier/adapter mismatch: tier1_formal (Lean/Coq proofs) paired with a numeric
# adapter; an analysis open problem (a universally quantified statement over
# functions/reals) cannot be settled by finitely many exact numeric checks.
# Demonstration: finite exact checks of a false universal claim all pass.
def claim(n):
    # Pseudo-claim: n^2 + n + 41 is prime for all n (false at n=40)
    v = n * n + n + 41
    return all(v % d for d in range(2, int(v ** 0.5) + 1))

passed = sum(claim(n) for n in range(40))
print('finite exact checks passing for n<40:', passed, '/ 40')
print('claim at n=40 (counterexample):', claim(40))
assert passed == 40 and not claim(40)

print('RESULT: FORM-21129 has no target statement, no payload schema, and a numeric adapter that cannot certify an analysis claim; any exact rational payload or finite check passes.')
