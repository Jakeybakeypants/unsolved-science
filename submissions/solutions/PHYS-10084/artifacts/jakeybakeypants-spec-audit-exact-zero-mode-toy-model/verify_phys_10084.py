from fractions import Fraction as F

# Pure-stdlib exact-arithmetic audit of PHYS-10084 (no numpy needed).
# Majorana form: H = (i/4) sum A_jk g_j g_k, A real antisymmetric. Zero modes = null vectors of A.
# Basis ordering: index 2j = gamma_A(j), 2j+1 = gamma_B(j).

def build(N, mu, t, D):
    n = 2 * N
    A = [[F(0)] * n for _ in range(n)]
    def put(a, b, v):
        A[a][b] = F(v)
        A[b][a] = -F(v)
    for j in range(N):
        put(2 * j, 2 * j + 1, -F(mu[j]))                  # onsite: -mu (c^dag c - 1/2)
    for j in range(N - 1):
        put(2 * j, 2 * (j + 1) + 1, F(D) - F(t))          # A_j  - B_{j+1}
        put(2 * j + 1, 2 * (j + 1), F(D) + F(t))          # B_j  - A_{j+1}
    return A

def rank(M):
    M = [row[:] for row in M]
    r = 0
    rows, cols = len(M), len(M[0])
    for c in range(cols):
        p = None
        for i in range(r, rows):
            if M[i][c] != 0:
                p = i
                break
        if p is None:
            continue
        M[r], M[p] = M[p], M[r]
        for i in range(r + 1, rows):
            if M[i][c] != 0:
                f = M[i][c] / M[r][c]
                M[i] = [x - f * y for x, y in zip(M[i], M[r])]
        r += 1
    return r

def matvec(A, v):
    return [sum(A[i][k] * v[k] for k in range(len(v))) for i in range(len(A))]

def unit(n, i):
    v = [F(0)] * n
    v[i] = F(1)
    return v

N = 12
n = 2 * N

# 1. Kitaev chain at the fine-tuned sweet spot mu=0, t=Delta=1
A = build(N, [0] * N, 1, 1)
null = n - rank(A)
v1, v2 = unit(n, 0), unit(n, n - 1)
ex1 = all(x == 0 for x in matvec(A, v1))
ex2 = all(x == 0 for x in matvec(A, v2))
print("[1] Kitaev sweet spot N=%d: exact nullity=%d; A*gamma_A(1)==0: %s; A*gamma_B(N)==0: %s; separation=%d sites" % (N, null, ex1, ex2, N - 1))
assert null == 2 and ex1 and ex2

# 2. Physically realistic perturbation: mu = 1/10 (still deep in the topological phase, |mu|<2t)
A2 = build(N, [F(1, 10)] * N, 1, 1)
null2 = n - rank(A2)
print("[2] Same chain, mu=1/10 (still topological): exact nullity=%d  -> 'zero approximation' check REJECTS it" % null2)
print("    true splitting is nonzero but ~ (mu/2t)^N = %.3e (exponentially small, never exactly 0)" % (0.05 ** N))
assert null2 == 0

# 3. Topologically TRIVIAL chain (t=Delta=0) with one fine-tuned site (mu_1=0): same exact-null-vector pass
mus = [0] + [1] * (N - 1)
A3 = build(N, mus, 0, 0)
null3 = n - rank(A3)
w1, w2 = unit(n, 0), unit(n, 1)   # gamma_A(1), gamma_B(1): SAME site
ex3 = all(x == 0 for x in matvec(A3, w1)) and all(x == 0 for x in matvec(A3, w2))
print("[3] Trivial (t=Delta=0) chain with one mu=0 site: exact nullity=%d, both null vectors exact: %s, both on site 1 (separation 0)" % (null3, ex3))
assert null3 == 2 and ex3

print("\nCONCLUSION: an exact_numeric_verifier with 'zero approximation' accepts a fine-tuned toy Hamiltonian")
print("(exact zero modes) as if it 'demonstrated Majorana zero modes', rejects the realistic exponentially-split")
print("case, and cannot distinguish topological (spatially separated) from trivial fine-tuned zero modes.")
print("Nothing in the spec addresses the actual physical questions (buildability, conclusive experimental evidence).")
