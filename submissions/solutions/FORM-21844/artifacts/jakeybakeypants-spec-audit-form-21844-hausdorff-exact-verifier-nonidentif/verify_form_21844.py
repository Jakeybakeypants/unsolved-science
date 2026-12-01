from fractions import Fraction as F


def solve(A, b):
    """Gaussian elimination with partial pivoting; works for floats and Fractions."""
    n = len(A)
    M = [list(A[i]) + [b[i]] for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        for r in range(c + 1, n):
            f = M[r][c] / M[c][c]
            for k in range(c, n + 1):
                M[r][k] -= f * M[c][k]
    x = [None] * n
    for i in range(n - 1, -1, -1):
        s = M[i][n] - sum(M[i][j] * x[j] for j in range(i + 1, n))
        x[i] = s / M[i][i]
    return x


print("FORM-21844 audit: Hausdorff moment problem vs exact_numeric_verifier")

# ---- Part 1: non-identifiability of the finite truncated Hausdorff moment problem
# Target: moments of Lebesgue measure on [0,1], m_k = 1/(k+1).
N = 7
nodes = [F(i, 6) for i in range(N)]
V = [[nodes[j] ** k for j in range(N)] for k in range(N)]
m = [F(1, k + 1) for k in range(N)]
w = solve(V, m)
print("rational weights of a 7-atom discrete measure:", [str(x) for x in w])
assert all(x > 0 for x in w), "weights must be positive for a genuine measure"
assert sum(w) == 1

agree = []
for k in range(12):
    mk = sum(w[j] * nodes[j] ** k for j in range(N))
    agree.append(mk == F(1, k + 1))
first_diff = agree.index(False)
print("exact-equality of moments k=0..11 (True = zero approximation):", agree)
print("first moment index where the atomic measure differs from Lebesgue:", first_diff)
assert first_diff >= 7 and all(agree[:first_diff])
print("=> a purely atomic measure (a different object from Lebesgue measure) passes an")
print("   'exact, zero-approximation' check on moments 0..%d, so exact verification of" % (first_diff - 1))
print("   truncated moment data does not identify the measure or any density.")

# ---- Part 2: exact criterion is blind to the numerical question
# The Hausdorff moment matrix for Lebesgue measure is the Hilbert matrix.
n = 14
Hx = [[F(1, i + j + 1) for j in range(n)] for i in range(n)]
bx = [sum(row) for row in Hx]  # exact RHS, solution is all ones
xe = solve(Hx, bx)
exact_err = max(abs(v - 1) for v in xe)
Hf = [[1.0 / (i + j + 1) for j in range(n)] for i in range(n)]
bf = [sum(row) for row in Hf]
xf = solve(Hf, bf)
float_err = max(abs(v - 1.0) for v in xf)
print("Hilbert n=14 exact-rational max error :", exact_err)
print("Hilbert n=14 float64 max error        : %.3e" % float_err)
assert exact_err == 0
assert float_err > 1e-2
print("=> 'zero approximation' admits only rational arithmetic and trivially passes, while")
print("   every genuine numerical-analysis answer (float algorithm, regularization, error")
print("   bound) is rejected by definition. The tier/adapter does not match the paper's")
print("   open questions about analysis and numerics (ill-posedness, stability, rates).")
print("PROOF COMPLETE: spec admits trivial exact passes and has no concrete target.")
