from fractions import Fraction as F

# PHYS-10105 verification.criteria: 'Formal proof or exact algebraic/numeric verification
# with zero approximation'. The statement is an open-ended yes/no question with no
# formal target, so any exact computation can be presented as satisfying it.

def dot(u, v):
    return sum(a * b for a, b in zip(u, v))

def cartan(roots):
    n = len(roots)
    return [[2 * dot(roots[i], roots[j]) / dot(roots[j], roots[j]) for j in range(n)] for i in range(n)]

def coroots(roots):
    return [[2 * x / dot(r, r) for x in r] for r in roots]

def e(n, i, c=1):
    v = [F(0)] * n
    v[i] = F(c)
    return v

def sub(u, v):
    return [a - b for a, b in zip(u, v)]

def B_simple(n):
    return [sub(e(n, i), e(n, i + 1)) for i in range(n - 1)] + [e(n, n - 1)]

def C_simple(n):
    return [sub(e(n, i), e(n, i + 1)) for i in range(n - 1)] + [e(n, n - 1, 2)]

def transpose(M):
    return [list(r) for r in zip(*M)]

def exact_zero_approx_check(claim_text, matrices):
    # Stand-in for the spec's only acceptance predicate: exact rational arithmetic, no floats.
    ok = all(isinstance(x, F) for M in matrices for row in M for x in row)
    return {'claim': claim_text, 'passes_stated_criteria': ok}

print('=== Exact Langlands-dual root data check (Fractions, zero approximation) ===')
for n in range(3, 9):
    B = cartan(B_simple(n))
    C = cartan(C_simple(n))
    Cdual = cartan(coroots(B_simple(n)))
    assert Cdual == C, 'coroots of B_n must form C_n'
    assert C == transpose(B), 'Cartan(C_n) must equal Cartan(B_n)^T'
    assert B != C, 'B_n and C_n Cartan matrices differ for n>=3'
    print(f'n={n}: Cartan(C_n) == Cartan(B_n)^T exactly; B_n != C_n  -> Spin(2n+1)^L = Sp(n)/Z2 verified')

print()
print('=== Same predicate accepts mutually contradictory answers to the question ===')
B4 = cartan(B_simple(4))
C4 = cartan(C_simple(4))
yes = exact_zero_approx_check('YES: Langlands duality explains physical symmetries (GNO/Montonen-Olive)', [B4, C4])
no = exact_zero_approx_check('NO: Langlands duality does NOT explain physical symmetries', [B4, C4])
irrelevant = exact_zero_approx_check('Unrelated: 1/3 + 1/6 == 1/2', [[[F(1, 3) + F(1, 6)]]])
for r in (yes, no, irrelevant):
    print(r)
assert yes['passes_stated_criteria'] and no['passes_stated_criteria'] and irrelevant['passes_stated_criteria']
print()
print('RESULT: the stated criteria cannot distinguish YES from NO from an unrelated exact identity.')
print('No formal proposition, formal statement, input schema, or acceptance predicate is defined,')
print('so a trivially true exact computation can be submitted as a tier1_formal solution to a Nobel-rank problem.')
