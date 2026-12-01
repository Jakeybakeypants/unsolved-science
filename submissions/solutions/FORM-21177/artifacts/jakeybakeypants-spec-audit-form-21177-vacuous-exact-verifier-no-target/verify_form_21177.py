from fractions import Fraction
import json

spec = {
    'title': 'Nonlocally Related PDE Systems: History, Recent Developments, and Open Problems',
    'statement': 'Peer-reviewed open frontier (2014, 0 citations) in Mathematics > Analysis & PDEs. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
}

# 1. The spec has no concrete target: no PDE system, no potential/conservation-law
# system, no claimed quantity, no reference value, no input schema.
math_tokens = ['u_t', 'u_x', 'PDE system', 'conservation law', 'potential system',
               'symmetry', 'equation', 'target', 'expected', 'reference value', 'tolerance']
body = (spec['statement'] + ' ' + spec['criteria']).lower()
found = [t for t in math_tokens if t.lower() in body]
print('target-defining tokens found in statement+criteria:', found)

# 2. A verifier faithfully implementing the criteria can only test 'some exact
# claim holds'. Nothing ties the claim to the problem, so any true exact
# identity is accepted.
def spec_verifier(submission):
    claim = submission['exact_claim']
    lhs, rhs = claim['lhs'], claim['rhs']
    return lhs == rhs  # zero approximation, exactly as the criteria demand

unrelated = {'exact_claim': {'lhs': Fraction(1, 2) + Fraction(1, 3), 'rhs': Fraction(5, 6)}}
trivial = {'exact_claim': {'lhs': Fraction(2) * 2, 'rhs': Fraction(4)}}
wrong = {'exact_claim': {'lhs': Fraction(1, 3) * 3, 'rhs': Fraction(2)}}
print('unrelated arithmetic identity accepted:', spec_verifier(unrelated))
print('trivial 2*2=4 accepted:', spec_verifier(trivial))
print('false claim rejected (only filter is internal truth):', not spec_verifier(wrong))

# 3. Tier/adapter mismatch: tier1_formal promises Lean/Coq proofs, but the adapter
# is an exact numeric comparator, which receives a payload and cannot elaborate a
# proof; a Lean file can only be treated as opaque text.
lean_payload = 'theorem foo : 1 = 1 := rfl'
def numeric_adapter(payload):
    if isinstance(payload, str):
        return 'cannot_check_formal_proof'
    return spec_verifier(payload)
print('adapter on Lean text:', numeric_adapter(lean_payload))
print('adapter on same-statement-as-any-other-problem payload:', numeric_adapter(trivial))

# 4. Statement is generic template text, identical for any Analysis & PDEs entry.
other = spec['statement'].replace('Analysis & PDEs', 'Number Theory')
print('statement identical modulo subfield name:', other.replace('Number Theory', 'X') == spec['statement'].replace('Analysis & PDEs', 'X'))

assert found == []
assert spec_verifier(unrelated) and spec_verifier(trivial)
print('RESULT: verifier accepts unrelated trivial exact claims; no problem-specific target exists')
