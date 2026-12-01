from fractions import Fraction
import math

# Literal implementation of the FORM-21563 criteria:
# 'exact algebraic/numeric verification with zero approximation'.
# The spec names no target, so the verdict cannot depend on the problem.

def literal_verifier(problem_id, claim):
    return Fraction(claim['lhs']) == Fraction(claim['rhs'])

print('=== Demo 1: target-free verifier accepts content-free claims ===')
trivial = [
    {'lhs': '1/1', 'rhs': '2/2'},
    {'lhs': '0', 'rhs': '0'},
    {'lhs': '3/4', 'rhs': '6/8'},
]
for c in trivial:
    a = literal_verifier('FORM-21563', c)
    b = literal_verifier('FORM-00001', c)
    print(c, 'FORM-21563 ->', a, '| unrelated problem ->', b)
    assert a and b
print('Verdict is identical for any problem id: criteria encode no chemoinformatics target.')

print()
print('=== Demo 2: memorizer passes an exact zero-error check on a fixed set ===')
# Toy chemoinformatics-style task: predict activity from a SMILES-like string.
train = ['CCO', 'CCN', 'CCC', 'CCCl', 'c1ccccc1', 'CC(=O)O', 'CCOC', 'CCS']
heldout = ['CCCC', 'CCCO', 'c1ccncc1', 'CC(C)O']

def true_activity(s):
    return Fraction(2 * len(s) + 1, 3)

train_y = {s: true_activity(s) for s in train}

def memorizer(s):
    # lookup table, no learning; falls back to 0 on unseen molecules
    return train_y.get(s, Fraction(0))

def genuine_model(s):
    return Fraction(2 * len(s) + 1, 3)

def sse(model, data):
    return sum((model(s) - true_activity(s)) ** 2 for s in data)

m_train = sse(memorizer, train)
g_train = sse(genuine_model, train)
m_held = sse(memorizer, heldout)
g_held = sse(genuine_model, heldout)
print('memorizer  exact train SSE =', m_train, '| heldout SSE =', float(m_held))
print('genuine    exact train SSE =', g_train, '| heldout SSE =', float(g_held))
assert m_train == 0 and g_train == 0
assert m_held > 0 and g_held == 0
print('Zero-approximation check on the fixed set cannot separate a lookup table from a real model.')

print()
print('=== Demo 3: arithmetic for exact numeric is unspecified ===')
vals = [1e16, 1.0, -1e16, 1.0]
left_to_right = 0.0
for v in vals:
    left_to_right += v
sorted_sum = 0.0
for v in sorted(vals):
    sorted_sum += v
exact = sum(Fraction(v) for v in vals)
print('float sum, given order  =', left_to_right)
print('float sum, sorted order =', sorted_sum)
print('math.fsum              =', math.fsum(vals))
print('Fraction exact sum     =', exact)
assert left_to_right != sorted_sum
assert exact == 2 and math.fsum(vals) == 2.0
print('Same data gives 1.0, 0.0 and 2.0 depending on summation order; no arithmetic is specified.')

print()
print('RESULT: FORM-21563 has no concrete target, and tier1_formal/exact_numeric_verifier is mismatched to an empirical chemoinformatics review (verifier_repo is pending).')
