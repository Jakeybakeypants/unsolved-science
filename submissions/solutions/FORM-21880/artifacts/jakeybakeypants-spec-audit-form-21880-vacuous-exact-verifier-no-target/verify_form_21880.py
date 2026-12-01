from itertools import product


def reorder(a, b):
    a >>= 1
    s = 0
    while a:
        s += bin(a & b).count('1')
        a >>= 1
    return -1 if (s & 1) else 1


def mul(A, B, sig):
    n = len(sig)
    out = [0] * (1 << n)
    for i, ai in enumerate(A):
        if ai == 0:
            continue
        for j, bj in enumerate(B):
            if bj == 0:
                continue
            sign = reorder(i, j)
            common = i & j
            for k in range(n):
                if common >> k & 1:
                    sign *= sig[k]
            out[i ^ j] += sign * ai * bj
    return out


def vec(x, y, z):
    v = [0] * 8
    v[1], v[2], v[4] = x, y, z
    return v


def count_unit_vector_roots(sig):
    # integer vectors a in [-2,2]^3 with a*a == -1 (roots of x^2+1 = (x-a)(x+a))
    target = [-1] + [0] * 7
    cnt = 0
    for x, y, z in product(range(-2, 3), repeat=3):
        a = vec(x, y, z)
        if mul(a, a, sig) == target:
            cnt += 1
    return cnt


CL03 = (-1, -1, -1)
CL30 = (1, 1, 1)

r03 = count_unit_vector_roots(CL03)
r30 = count_unit_vector_roots(CL30)
print('Same polynomial x^2+1 = (x-a)(x+a), a a grade-1 integer vector:')
print('  Cl(0,3) factorizations found:', r03)
print('  Cl(3,0) factorizations found:', r30)

# Left polynomial with central x: (x-a)(x+a) = x^2 - a*a
e1 = vec(1, 0, 0)
sq03 = mul(e1, e1, CL03)[0]
sq30 = mul(e1, e1, CL30)[0]
print('  e1*e1 in Cl(0,3):', sq03, ' in Cl(3,0):', sq30)
print('  (x-e1)(x+e1) = x^2 + %d in Cl(0,3), x^2 + %d in Cl(3,0)' % (-sq03, -sq30))

# Vacuous verifier: spec names no target, so any exact identity is accepted
def spec_verifier(claim_is_exact_identity):
    return bool(claim_is_exact_identity)

trivial_claim = mul(e1, e1, CL03) == mul(e1, e1, CL03)
print('Verifier accepts trivial self-identity as a result:', spec_verifier(trivial_claim))

assert r03 == 6 and r30 == 0
assert sq03 == -1 and sq30 == 1
print('PROOF: outcome flips with unspecified signature; verifier has no target, so a tautology passes.')
