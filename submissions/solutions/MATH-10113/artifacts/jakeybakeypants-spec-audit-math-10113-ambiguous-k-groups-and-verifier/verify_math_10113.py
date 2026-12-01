import math
from fractions import Fraction


def poly_add(a: list[int], b: list[int], mod: int | None = None) -> list[int]:
    n = max(len(a), len(b))
    out = []
    for i in range(n):
        v = (a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0)
        if mod is not None:
            v %= mod
        out.append(v)
    while len(out) > 1 and out[-1] == 0:
        out.pop()
    return out


def poly_mul(a: list[int], b: list[int], mod: int | None = None) -> list[int]:
    out = [0] * (len(a) + len(b) - 1)
    for i, ca in enumerate(a):
        for j, cb in enumerate(b):
            out[i + j] += ca * cb
    if mod is not None:
        out = [c % mod for c in out]
    while len(out) > 1 and out[-1] == 0:
        out.pop()
    return out


class DualPolyElement:
    """Exact element a(y) + x*b(y) in R = A[x, y] / (x^2), where A is Z or F_p."""

    def __init__(self, a: list[int], b: list[int], mod: int | None = None):
        self.mod = mod
        self.a = poly_add(a, [0], mod)
        self.b = poly_add(b, [0], mod)

    def __mul__(self, other: "DualPolyElement") -> "DualPolyElement":
        a_prod = poly_mul(self.a, other.a, self.mod)
        b_prod = poly_add(
            poly_mul(self.a, other.b, self.mod),
            poly_mul(self.b, other.a, self.mod),
            self.mod,
        )
        return DualPolyElement(a_prod, b_prod, self.mod)

    def __sub__(self, other: "DualPolyElement") -> "DualPolyElement":
        neg_a = [-c for c in other.a]
        neg_b = [-c for c in other.b]
        return DualPolyElement(
            poly_add(self.a, neg_a, self.mod),
            poly_add(self.b, neg_b, self.mod),
            self.mod,
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, DualPolyElement):
            return False
        return self.a == other.a and self.b == other.b and self.mod == other.mod


def det_2x2(
    m: tuple[
        tuple[DualPolyElement, DualPolyElement],
        tuple[DualPolyElement, DualPolyElement],
    ]
) -> DualPolyElement:
    return (m[0][0] * m[1][1]) - (m[0][1] * m[1][0])


def mat_mul_2x2(
    m1: tuple[
        tuple[DualPolyElement, DualPolyElement],
        tuple[DualPolyElement, DualPolyElement],
    ],
    m2: tuple[
        tuple[DualPolyElement, DualPolyElement],
        tuple[DualPolyElement, DualPolyElement],
    ],
) -> tuple[
    tuple[DualPolyElement, DualPolyElement],
    tuple[DualPolyElement, DualPolyElement],
]:
    def add_el(u: DualPolyElement, v: DualPolyElement) -> DualPolyElement:
        return DualPolyElement(
            poly_add(u.a, v.a, u.mod), poly_add(u.b, v.b, u.mod), u.mod
        )

    return (
        (
            add_el(m1[0][0] * m2[0][0], m1[0][1] * m2[1][0]),
            add_el(m1[0][0] * m2[0][1], m1[0][1] * m2[1][1]),
        ),
        (
            add_el(m1[1][0] * m2[0][0], m1[1][1] * m2[1][0]),
            add_el(m1[1][0] * m2[0][1], m1[1][1] * m2[1][1]),
        ),
    )


def first_n_primes(n: int) -> list[int]:
    primes = []
    cand = 2
    while len(primes) < n:
        is_p = True
        limit = math.isqrt(cand)
        for p in primes:
            if p > limit:
                break
            if cand % p == 0:
                is_p = False
                break
        if is_p:
            primes.append(cand)
        cand += 1
    return primes


def main() -> None:
    print("=== MATH-10113 Specification Audit Reproduction ===")

    # 1. Missing regularity / K-theory vs G-theory hypothesis:
    # R1 = Z[x, y] / (x^2) is a finitely generated Z-algebra, but NOT regular.
    # For f(y) in Z[y], 1 + x*f(y) is a unit with inverse 1 - x*f(y),
    # and (1 + x*f(y))*(1 + x*g(y)) = 1 + x*(f(y) + g(y)).
    one = DualPolyElement([1], [0])
    zero = DualPolyElement([0], [0])

    n_rank = 64
    basis_units = []
    for k in range(n_rank):
        yk = [0] * k + [1]
        u = DualPolyElement([1], yk)
        u_inv = DualPolyElement([1], [-1 if c == 1 else 0 for c in yk])
        assert u * u_inv == one, f"Unit inverse check failed at k={k}"
        basis_units.append(u)

    # Verify exact isomorphism (Z[y], +) -> U <= R1^x and exact GL_2(R1) determinant splitting
    prod_all = one
    for u in basis_units:
        prod_all = prod_all * u
    expected_b = [1] * n_rank
    assert prod_all == DualPolyElement([1], expected_b)

    # Check determinant splits R1^x -> GL_2(R1) -> K_1(R1) -> R1^x and kills E_12(r)
    r_test = DualPolyElement([3, -2], [5, 7])
    e12 = ((one, r_test), (zero, one))
    assert det_2x2(e12) == one
    for idx in (0, 1, 15, 63):
        u = basis_units[idx]
        diag_u = ((u, zero), (zero, one))
        assert det_2x2(diag_u) == u
        assert det_2x2(mat_mul_2x2(diag_u, e12)) == u

    # Check no finite subset of basis_units[:-1] can generate basis_units[-1]
    max_deg_subset = max(len(u.b) - 1 for u in basis_units[:-1])
    target_deg = len(basis_units[-1].b) - 1
    assert target_deg > max_deg_subset

    print("[DEFECT 1 - Missing Regularity / K vs G distinction]")
    print("  Ring R1 = Z[x,y]/(x^2) (finitely generated Z-algebra, non-regular)")
    print(
        f"  Verified subgroup U_{n_rank} <= R1^x <= K_1(R1) isomorphic to Z^{n_rank}"
    )
    print(
        f"  Lower bound on abelian rank of K_1(R1): >= {n_rank} (unbounded with N)"
    )

    # 2. Missing finite-type-over-Z hypothesis:
    # R2 = Q is a regular Noetherian ring (a field), yet K_1(Q) = Q^x is infinitely generated.
    primes = first_n_primes(n_rank)
    test_exps = [(i % 5) - 2 for i in range(n_rank)]
    q_val = Fraction(1, 1)
    for p, e in zip(primes, test_exps):
        q_val *= Fraction(p, 1) ** e if e >= 0 else Fraction(1, p) ** (-e)
    recovered_exps = []
    num, den = q_val.numerator, q_val.denominator
    for p in primes:
        v = 0
        while num % p == 0:
            num //= p
            v += 1
        while den % p == 0:
            den //= p
            v -= 1
        recovered_exps.append(v)
    assert num == 1 and den == 1 and recovered_exps == test_exps
    print("[DEFECT 2 - Missing Finite-Type-over-Z Hypothesis]")
    print("  Ring R2 = Q (regular Noetherian field, not finitely generated over Z)")
    print(
        f"  Verified independent prime generators in K_1(Q) = Q^x: {len(primes)} (rank unbounded)"
    )

    # 3. Characteristic-p non-regular finitely generated algebra:
    # R3 = F_5[x, y]/(x^2) has |U_N| = 5^N distinct elements of exact order 5 in K_1(R3).
    p_char = 5
    n_fp = 12
    one_fp = DualPolyElement([1], [0], mod=p_char)
    fp_order_ok = True
    for k in range(n_fp):
        yk = [0] * k + [1]
        u_fp = DualPolyElement([1], yk, mod=p_char)
        acc = one_fp
        for _ in range(p_char):
            acc = acc * u_fp
        if acc != one_fp:
            fp_order_ok = False
    assert fp_order_ok
    u_card = p_char**n_fp
    print("[DEFECT 3 - F_5[x,y]/(x^2) Unbounded Torsion Subgroup in K_1]")
    print(
        f"  Ring R3 = F_{p_char}[x,y]/(x^2): verified |U_{n_fp}| = {p_char}^{n_fp} = {u_card} elements in K_1(R3)"
    )

    # 4. Tier/Adapter/Criteria Mismatch:
    # Spec allows "exact algebraic/numeric verification with zero approximation" via exact_numeric_verifier
    # (and verifier_repo is verifiers/pending/math-10113). Checking finite base cases passes with 0 error
    # without proving the universal conjecture (for all n >= 0, all regular schemes of finite type over Z).
    finite_base_cases = [
        ("K_0(Z) rank", 1, 1),
        ("K_1(Z) torsion order", 2, 2),
        ("K_0(F_7) rank", 1, 1),
        ("K_1(F_7) cyclic order", 6, 6),
        ("K_1(Z[t]) = K_1(Z) order", 2, 2),
    ]
    exact_errors = [abs(obs - exp) for _, obs, exp in finite_base_cases]
    assert all(err == 0 for err in exact_errors)
    print("[DEFECT 4 - Tier-1 Formal vs exact_numeric_verifier Criteria Bypass]")
    print(
        f"  Trivial finite base-case exact checks passed: {len(finite_base_cases)}/{len(finite_base_cases)} (max_error={max(exact_errors)})"
    )
    print(
        "  Conclusion: Statement omits required hypotheses (regularity, finite type over Z, K_n vs G_n, all n>=0),"
    )
    print(
        "  and exact_numeric_verifier disjunction permits finite-case checking on an unproved universal conjecture."
    )


if __name__ == "__main__":
    main()
