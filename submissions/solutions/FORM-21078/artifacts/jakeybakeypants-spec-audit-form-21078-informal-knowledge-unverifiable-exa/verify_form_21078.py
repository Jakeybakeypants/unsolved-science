import hashlib

# FORM-21078: statements about decidable sets X of N that 'contain informal notions
# and refer to the current knowledge on X'. The catalog entry gives no concrete
# statement, yet it assigns tier1_formal + exact_numeric_verifier ('zero approximation').
#
# Demonstration 1: any exact numeric certificate a contributor can submit is a
# finite computation over a bounded range. It cannot separate decidable sets whose
# finiteness (the typical open question about X) differs.
# Demonstration 2: the truth of a 'current knowledge' statement is a function of
# time/literature state, not of X, so a fixed exact verifier cannot be defined.

B = 10**6
BIG = 10**9

sets = {
    'X_empty (finite)':        lambda n: False,
    'X_late_finite (finite)':  lambda n: BIG <= n <= BIG + 5,
    'X_late_infinite (inf.)':  lambda n: n >= BIG,
}
truth_finite = {
    'X_empty (finite)': True,
    'X_late_finite (finite)': True,
    'X_late_infinite (inf.)': False,
}

def exact_certificate(pred, bound):
    # zero-approximation exact computation: the full list of members <= bound
    members = [n for n in range(bound + 1) if pred(n)]
    return hashlib.sha256(repr(members).encode()).hexdigest()[:16], len(members)

print('== Demo 1: exact bounded certificates cannot decide a claim such as "X is finite" ==')
certs = {}
for name, p in sets.items():
    c = exact_certificate(p, B)
    certs[name] = c
    print(f'{name:26s} cert={c[0]} members<=B={c[1]} truly_finite={truth_finite[name]}')

identical = len(set(certs.values())) == 1
print('All three certificates identical:', identical)
# a bounded-range verifier accepting the claim 'X is finite / has no element > B'
accepted = [n for n in sets if certs[n][1] == 0]
false_pos = [n for n in accepted if not truth_finite[n]]
print('Sets accepted by bounded exact check for claim "X finite":', accepted)
print('FALSE POSITIVES (claim false but verifier passes):', false_pos)
assert identical and len(false_pos) == 1

print()
print('== Demo 2: "current knowledge" statements have time-dependent truth ==')
# Same X, same mathematics, same payload; only the literature state differs.
literature = {
    2021: set(),
    2022: {'algorithm_for_finiteness_of_X'},
}

def statement_no_known_algorithm(year):
    # informal statement 'there is no known algorithm deciding finiteness of X'
    return 'algorithm_for_finiteness_of_X' not in literature[year]

for y in (2021, 2022):
    print(y, 'statement holds:', statement_no_known_algorithm(y))
assert statement_no_known_algorithm(2021) != statement_no_known_algorithm(2022)
print('Truth value flips with no change to X or to any submitted exact numeric data;')
print('exact_numeric_verifier has no input schema for this, and Lean/Coq cannot state it.')
print('LOOPHOLE CONFIRMED: tier/adapter mismatch + unformalized informal predicate.')
