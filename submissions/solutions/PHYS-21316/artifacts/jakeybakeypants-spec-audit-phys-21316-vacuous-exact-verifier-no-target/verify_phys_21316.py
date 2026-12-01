from fractions import Fraction
import math
import random

# PHYS-21316: statement is a catalog template for a review paper (Universe 12(3):61)
# on neutrino production in strongly magnetized quark matter. No concrete target,
# observable, units, or acceptance threshold is given. Criteria: 'exact algebraic/
# numeric verification with zero approximation'.

def literal_verifier(payload):
    # Literal reading of the criteria: every claimed exact identity must hold
    # with zero approximation. Nothing links it to the physics of the source paper.
    ok = True
    for lhs, rhs in payload['identities']:
        ok = ok and (Fraction(lhs[0], lhs[1]) == Fraction(rhs[0], rhs[1]))
    return ok

# 1. Vacuous / unrelated payloads pass.
trivial = {'identities': [((1, 2), (2, 4)), ((3, 1), (6, 2))]}
unrelated = {'identities': [((22, 7), (22, 7))], 'note': 'nothing about neutrinos'}
print('trivial arithmetic payload accepted:', literal_verifier(trivial))
print('unrelated payload accepted:', literal_verifier(unrelated))

# 2. Physical quantities (emissivity ~ sum over Landau levels of transcendental
# weights) cannot be checked with zero approximation in floating point; the
# result depends on summation order, so the criterion is ill-defined.
weights = [math.exp(-n * 0.37) * (2 - (1 if n == 0 else 0)) for n in range(200)]
ref = math.fsum(weights)
rng = random.Random(1)
distinct = set()
for _ in range(50):
    w = weights[:]
    rng.shuffle(w)
    s = 0.0
    for x in w:
        s += x
    distinct.add(s)
print('distinct float totals from same terms (reordered):', len(distinct))
print('exact-equality matches to fsum reference:', sum(1 for d in distinct if d == ref), 'of', len(distinct))
print('0.1*10 == 1.0 ?', sum([0.1] * 10) == 1.0)

assert literal_verifier(trivial) and literal_verifier(unrelated)
assert len(distinct) > 1
print('PROOF: tier1_formal/exact_numeric_verifier is satisfiable by physics-free payloads, and zero-approximation equality on physical sums is order dependent.')
