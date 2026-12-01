from fractions import Fraction as F


def mm(A, B):
    n = len(A)
    return [[sum(A[i][k] * B[k][j] for k in range(n)) for j in range(n)] for i in range(n)]


def kron(A, B):
    na, nb = len(A), len(B)
    return [[A[i // nb][j // nb] * B[i % nb][j % nb] for j in range(na * nb)] for i in range(na * nb)]


def ident(n):
    return [[F(1) if i == j else F(0) for j in range(n)] for i in range(n)]


I2 = ident(2)
I4 = ident(4)
P = [[F(1), F(0), F(0), F(0)],
     [F(0), F(0), F(1), F(0)],
     [F(0), F(1), F(0), F(0)],
     [F(0), F(0), F(0), F(1)]]
P23 = kron(I2, P)


def add(A, B):
    return [[A[i][j] + B[i][j] for j in range(len(A))] for i in range(len(A))]


def scal(c, A):
    return [[c * A[i][j] for j in range(len(A))] for i in range(len(A))]


def ybe_holds(Rfun, grid):
    # Exact check: R12(u-v) R13(u) R23(v) == R23(v) R13(u) R12(u-v)
    for u in grid:
        for v in grid:
            R12 = kron(Rfun(u - v), I2)
            R13 = mm(mm(P23, kron(Rfun(u), I2)), P23)
            R23 = kron(I2, Rfun(v))
            lhs = mm(mm(R12, R13), R23)
            rhs = mm(mm(R23, R13), R12)
            if lhs != rhs:
                return False
    return True


grid = [F(k, 3) for k in range(-4, 5)]

print('Exact rational arithmetic (fractions.Fraction), zero approximation.')
print('Generic criterion: exact algebraic verification of an integrable-model identity (Yang-Baxter).')
print()

# Nontrivial: Yang rational R-matrix, eta is arbitrary => parameter not identified
for eta in [F(1), F(2, 7), F(-5, 3)]:
    ok = ybe_holds(lambda u, e=eta: add(scal(u, I4), scal(e, P)), grid)
    print('Yang R(u)=u*I+eta*P, eta=%s : YBE exact pass = %s' % (eta, ok))
    assert ok

# Trivial / degenerate 'solutions' that pass the same exact check
triv = {
    'R=Identity (no interaction, constant)': lambda u: I4,
    'R=Permutation P (constant)': lambda u: P,
    'R(u)=f(u)*Identity, f=u^3+5 (arbitrary scalar function)': lambda u: scal(u ** 3 + 5, I4),
    'R(u)=0 (zero matrix)': lambda u: scal(F(0), I4),
}
n_trivial_pass = 0
for name, fn in triv.items():
    ok = ybe_holds(fn, grid)
    print('%-60s exact pass = %s' % (name, ok))
    n_trivial_pass += int(ok)
    assert ok

# Verifier does discriminate wrong matrices, but only relative to a self-chosen target
bad = lambda u: [[(u + 1 + (F(1, 7) if (i == 0 and j == 0) else F(0))) if i == j else (F(1) if (i, j) in ((1, 2), (2, 1)) else F(0)) for j in range(4)] for i in range(4)]
bad_ok = ybe_holds(bad, grid)
print('Perturbed R (entry 00 += 1/7): exact pass = %s' % bad_ok)
assert not bad_ok

print()
print('RESULT: %d/%d degenerate submissions (including R=0) pass the exact check;' % (n_trivial_pass, len(triv)))
print('PHYS-20877 fixes no target model, no required identity, no non-degeneracy condition, no nontrivial-solution constraint.')
print('An exact_numeric_verifier/tier1_formal gate can therefore be satisfied without addressing any open problem.')
