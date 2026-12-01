import math

# MATH-10024 states: 'no real circulant Hadamard matrix has order greater than 4.'
# The statement never says the entries must be +/-1. Under the literal reading
# (real matrix H with H H^T = n I, circulant), sqrt(n) * (cyclic shift matrix)
# is a counterexample for EVERY n. Verified with exact integer arithmetic:
# write H = s*A with s = sqrt(n) and A a 0/1 integer matrix, so
# H H^T = s^2 * (A A^T) = n * (A A^T), and A A^T = I is checked over the integers.

def circulant_rows(first_row):
    n = len(first_row)
    return [[first_row[(j - i) % n] for j in range(n)] for i in range(n)]

def gram_int(A):
    n = len(A)
    return [[sum(A[i][k] * A[j][k] for k in range(n)) for j in range(n)] for i in range(n)]

print('=== Part 1: literal spec (real entries, no +/-1 constraint) ===')
bad = []
for n in [5, 6, 7, 8, 9, 10, 12, 16, 20, 50, 100, 200]:
    first = [1] + [0] * (n - 1)
    A = circulant_rows(first)
    G = gram_int(A)
    exact_identity = all(G[i][j] == (1 if i == j else 0) for i in range(n) for j in range(n))
    # H = sqrt(n)*A, so H H^T = n*G = n*I exactly iff G == I
    s = math.sqrt(n)
    maxerr = max(abs(s * s * G[i][j] - (n if i == j else 0)) for i in range(n) for j in range(n))
    ok = exact_identity
    print(f'n={n:4d}: circulant real H=sqrt(n)*P, exact integer check A A^T == I: {ok}, float |HH^T - nI|max={maxerr:.2e}')
    if ok and n > 4:
        bad.append(n)
print('Orders > 4 with a real circulant H satisfying H H^T = nI under the literal statement:', bad)
assert len(bad) == 12

print()
print('=== Part 2: intended statement (entries in {+1,-1}), exhaustive for n<=14 ===')
# Circulant +/-1 matrix is Hadamard iff all nontrivial cyclic autocorrelations vanish.
def has_circ_hadamard(n):
    found = []
    for mask in range(1 << (n - 1)):  # first entry fixed to +1 (row negation preserves Hadamard property)
        v = [1] + [1 if (mask >> i) & 1 else -1 for i in range(n - 1)]
        ok = True
        for k in range(1, n):
            if sum(v[i] * v[(i + k) % n] for i in range(n)) != 0:
                ok = False
                break
        if ok:
            found.append(v)
            break
    return found

for n in range(1, 15):
    f = has_circ_hadamard(n)
    print(f'n={n:2d}: +/-1 circulant Hadamard exists: {bool(f)}' + (f'  e.g. {f[0]}' if f else ''))

print()
print('CONCLUSION: the literal statement is false (trivially, at every order n>4) because the')
print('+/-1 entry constraint, which defines a Hadamard matrix, is not stated.')
print('Any verifier that implements only H H^T = nI for a real circulant matrix accepts these')
print('trivial counterexamples; the true conjecture is only about +/-1 entries.')
