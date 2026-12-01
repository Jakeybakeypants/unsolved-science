from fractions import Fraction
import json

# Model of the verifier contract in FORM-20564: tier1_formal / exact_numeric_verifier,
# criteria = 'exact algebraic/numeric verification with zero approximation'.
# The catalog statement names NO concrete claim, so the only thing a verifier can
# check is internal self-consistency of the submitted payload (lhs == rhs).

def parse_exact(s):
    # exact rational arithmetic for sums of fractions / integers, no floats
    total = Fraction(0)
    for term in str(s).replace(' ', '').split('+'):
        total += Fraction(term)
    return total

def exact_numeric_verifier(payload):
    lhs = parse_exact(payload['lhs'])
    rhs = parse_exact(payload['rhs'])
    return lhs == rhs

# Payloads that satisfy 'zero approximation' yet say nothing about the
# algorithmic complexity of any mathematical problem (the source paper's topic).
trivial = [
    {'lhs': '1/2+1/3', 'rhs': '5/6'},
    {'lhs': '2+2', 'rhs': '4'},
    {'lhs': '0', 'rhs': '0'},
]
# A genuinely false claim is rejected, so the check is exact but target-free.
false_claim = {'lhs': '1/2+1/3', 'rhs': '4/5'}

results = [exact_numeric_verifier(p) for p in trivial]
print('trivial payloads accepted:', results)
print('false payload accepted   :', exact_numeric_verifier(false_claim))

# Nothing in the payload schema references a problem, a complexity bound, an
# algorithm, an instance family, or the source paper (W2396918430).
referenced = [k for p in trivial for k in p if k not in ('lhs', 'rhs')]
print('payload fields tying claim to the problem:', referenced)

assert all(results)
assert not exact_numeric_verifier(false_claim)
assert referenced == []
print(json.dumps({'accepted_without_addressing_problem': len(results), 'target_binding_fields': 0}))
print('PROOF: exact verifier passes arbitrary true identities; spec binds no target claim.')
