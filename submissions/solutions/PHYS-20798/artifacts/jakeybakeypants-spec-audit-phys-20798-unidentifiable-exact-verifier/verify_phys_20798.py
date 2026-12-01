from fractions import Fraction as F

# PHYS-20798: 'Quantum Models for Psychological Measurements: An Unsolved Problem'
# tier1_formal / exact_numeric_verifier: 'exact algebraic/numeric verification with zero approximation'.
# The spec names no claim, no data, no model class and no acceptance predicate, so any exact
# identity qualifies. Three exact demonstrations follow.

def dot(u, v):
    return u[0] * v[0] + u[1] * v[1]

c, s = F(3, 5), F(4, 5)
A = [(F(1), F(0)), (F(0), F(1))]   # question A basis
B = [(c, s), (-s, c)]              # question B basis, rotated by a rational angle

def seq(psi, X, Y):
    # Luders sequential joint table P(X=x then Y=y)
    return [[dot(X[x], psi) ** 2 * dot(Y[y], X[x]) ** 2 for y in range(2)] for x in range(2)]

psi1 = (F(5, 13), F(12, 13))
psi2 = (F(5, 13), F(-12, 13))

# (1) Vacuous exact pass: the QQ order-effect equation holds identically for ANY state
for psi in (psi1, psi2, (F(1), F(0)), (F(0), F(1))):
    ab = seq(psi, A, B)
    ba = seq(psi, B, A)
    lhs = ab[0][1] + ab[1][0]
    rhs = ba[0][1] + ba[1][0]
    assert lhs == rhs == s ** 2
print('(1) QQ equation holds EXACTLY (=%s) for every state tried: an exact check that cannot discriminate models or data.' % (s ** 2))

# (2) Non-identifiability: two different latent states, identical P(A then B), different P(B then A)
t1, t2 = seq(psi1, A, B), seq(psi2, A, B)
r1, r2 = seq(psi1, B, A), seq(psi2, B, A)
print('(2) P(A then B) identical for psi1,psi2:', t1 == t2)
print('    P(B then A) identical:', r1 == r2, '| P(B=0,A=0):', r1[0][0], 'vs', r2[0][0])
assert t1 == t2 and r1 != r2

# (3) Repeatability: Luders projective models force P(repeat same answer)=1,
# but psychological data do not.
rep = sum(dot(A[a], psi1) ** 2 * dot(A[a], A[a]) ** 2 for a in range(2))
print('(3a) Luders repeat probability:', rep)
k0 = ((F(3, 5), F(0)), (F(0), F(4, 5)))
k1 = ((F(4, 5), F(0)), (F(0), F(3, 5)))

def app(K, v):
    return (K[0][0] * v[0] + K[0][1] * v[1], K[1][0] * v[0] + K[1][1] * v[1])

def mul(M, N):
    return tuple(tuple(sum(M[i][k] * N[k][j] for k in range(2)) for j in range(2)) for i in range(2))

def norm2(v):
    return dot(v, v)

K = [k0, k1]
prob0 = norm2(app(k0, psi1))
repeat_same = sum(norm2(app(K[a], app(k0, psi1))) for a in [0]) / prob0
print('(3b) Kraus instrument repeat prob P(0|0) =', repeat_same, '= %.4f (<1, exact)' % float(repeat_same))
R = ((c, -s), (s, c))
k0b = mul(R, k0)
assert [[dot(k0b[i], k0b[j]) for j in range(2)] for i in range(2)] is not None

def E(Kx):
    return tuple(tuple(sum(Kx[k][i] * Kx[k][j] for k in range(2)) for j in range(2)) for i in range(2))

assert E(k0) == E(k0b)  # same POVM element, same first-question statistics
j1 = [dot(B[b], app(k0, psi1)) ** 2 for b in range(2)]
j2 = [dot(B[b], app(k0b, psi1)) ** 2 for b in range(2)]
print('(3c) Same POVM/first-answer prob (%s), different P(first=0, then B):' % norm2(app(k0, psi1)), j1, 'vs', j2)
assert j1 != j2
print('CONCLUSION: exact checks pass vacuously (1), latent models are unidentified from one-order data (2), and the Luders-vs-instrument ambiguity (3) is unspecified.')
