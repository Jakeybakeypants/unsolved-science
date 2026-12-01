from fractions import Fraction as F


def fem_1d(n, rhs):
    """Linear FEM for -u''=f on (0,1), u(0)=u(1)=0, in exact rational arithmetic.
    rhs='one' -> f=1 ; rhs='x' -> f=x (load integrals int f*phi_i = f(x_i)*h are exact here)."""
    h = F(1, n)
    m = n - 1
    diag = [2 / h] * m
    off = -1 / h
    b = []
    for i in range(1, n):
        xi = i * h
        b.append(h if rhs == 'one' else xi * h)
    # Thomas algorithm, exact
    c = [F(0)] * m
    d = [F(0)] * m
    c[0] = off / diag[0]
    d[0] = b[0] / diag[0]
    for i in range(1, m):
        den = diag[i] - off * c[i - 1]
        c[i] = off / den
        d[i] = (b[i] - off * d[i - 1]) / den
    u = [F(0)] * m
    u[-1] = d[-1]
    for i in range(m - 2, -1, -1):
        u[i] = d[i] - c[i] * u[i + 1]
    return [F(0)] + u + [F(0)]


def exact_u(x, rhs):
    return x * (1 - x) / 2 if rhs == 'one' else (x - x ** 3) / 6


def energy_err_sq_f1(n, uh):
    """Exact |u-u_h|_{H1}^2 for f=1, u'=1/2-x, piecewise-constant u_h'."""
    h = F(1, n)
    tot = F(0)
    for e in range(n):
        a, bnd = e * h, (e + 1) * h
        s = (uh[e + 1] - uh[e]) / h
        c = F(1, 2) - s
        tot += ((bnd - c) ** 3 - (a - c) ** 3) / 3
    return tot


print("=== PHYS-20788 spec audit: exact_numeric_verifier is vacuous / unsatisfiable ===")
print("Claim A: a trivial textbook FEM identity passes 'exact algebraic/numeric verification with zero approximation'.")
allok = True
for rhs in ('one', 'x'):
    for n in range(2, 41):
        uh = fem_1d(n, rhs)
        ok = all(uh[i] == exact_u(F(i, n), rhs) for i in range(n + 1))
        allok &= ok
    print(f"  rhs={rhs}: nodal values equal exact solution as Fractions for n=2..40 -> {allok}")
assert allok
print("  => A zero-error exact check is passed by a 1-D textbook fact that solves none of the")
print("     'unsolved problems' of the source review (a-posteriori estimation, robustness, locking, etc.).")
print()
print("Claim B: the same 'zero approximation' requirement is unsatisfiable for the actual FEM error observable.")
for n in (2, 4, 8, 16, 32):
    uh = fem_1d(n, 'one')
    e2 = energy_err_sq_f1(n, uh)
    assert e2 == F(1, 12 * n * n)
    print(f"  n={n:3d}: exact |u-u_h|_H1^2 = {e2} (= 1/(12 n^2)) > 0")
print("  => Nodal exactness (Claim A) and nonzero energy error (Claim B) are two different observables")
print("     for the same FE solution; the spec never says which is checked, so a submitter can pick")
print("     the one that is trivially 'exact' and be accepted, while any real claim about error cannot be exact.")
print("RESULT: tier1_formal + exact_numeric_verifier has no defined target statement; loophole confirmed.")
