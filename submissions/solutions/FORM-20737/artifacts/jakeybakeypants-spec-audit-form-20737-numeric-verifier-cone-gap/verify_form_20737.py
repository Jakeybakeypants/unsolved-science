from fractions import Fraction


def mat_mul_2x2(a, b):
    return [
        [
            a[0][0] * b[0][0] + a[0][1] * b[1][0],
            a[0][0] * b[0][1] + a[0][1] * b[1][1],
        ],
        [
            a[1][0] * b[0][0] + a[1][1] * b[1][0],
            a[1][0] * b[0][1] + a[1][1] * b[1][1],
        ],
    ]


def mat_l1_op_norm(a):
    col0 = abs(a[0][0]) + abs(a[1][0])
    col1 = abs(a[0][1]) + abs(a[1][1])
    return max(col0, col1)


def main():
    spec = {
        "id": "FORM-20737",
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-20737",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
            "with zero approximation, submitted via reproducible PR."
        ),
    }
    print("=== FORM-20737 Spec Audit Repro ===")
    print(f"Tier: {spec['tier']} | Adapter: {spec['adapter']} | Repo: {spec['verifier_repo']}")
    print("Loophole 1: Criteria allows 'Formal proof OR exact algebraic/numeric verification'")
    print("for a universal open-problem family in cone metric spaces over Banach algebras.")
    print()

    # Part A: Finite-dimensional exact rational algebra M_2(Q) with normal cone P_+
    # Every closed solid cone in finite dimensions is normal; here K = 1 in max-entry norm.
    k = [[Fraction(1, 2), Fraction(10, 1)], [Fraction(0, 1), Fraction(1, 2)]]
    k_norm_1 = mat_l1_op_norm(k)
    rho_k = Fraction(1, 2)  # Upper triangular eigenvalues are both 1/2

    cur = [[Fraction(1, 1), Fraction(0, 1)], [Fraction(0, 1), Fraction(1, 1)]]
    for step in range(1, 21):
        cur = mat_mul_2x2(cur, k)
    k20_norm = mat_l1_op_norm(cur)

    print("Part A (Finite-dim M_2(Q), normal entrywise cone):")
    print(f"  ||k||_1 = {k_norm_1} (= {float(k_norm_1):.2f}) > 1, spectral radius rho(k) = {rho_k} < 1")
    print(f"  Exact ||k^20||_1 = {k20_norm} (= {float(k20_norm):.6f}) -> 0")
    print("  An exact_numeric_verifier check passes on finite instances yet only tests normal cones.")
    print()

    # Part B: Infinite-dimensional Banach algebra C^1([0,1]) with pointwise non-negative cone P
    # Norm: ||f||_{C^1} = ||f||_inf + ||f'||_inf (submultiplicative Banach algebra norm).
    # Consider exact polynomials x_n(t) = (1/n) * t^n and y_n(t) = 1/n on [0, 1].
    # Since 0 <= t^n <= 1 on [0,1], we have 0 <= x_n <= y_n in the cone P.
    print("Part B (Infinite-dim C^1([0,1]), non-normal cone obstruction):")
    ratios = []
    for n in (1, 10, 100, 1000):
        norm_y = Fraction(1, n)  # ||y_n||_inf = 1/n, ||y_n'||_inf = 0
        norm_x = Fraction(1, n) + Fraction(1, 1)  # ||x_n||_inf = 1/n, ||x_n'||_inf = 1
        ratio = norm_x / norm_y
        ratios.append(int(ratio))
        print(f"  n={n:4d}: 0 <= x_n <= y_n, ||y_n||={str(norm_y):>6s}, ||x_n||={str(norm_x):>9s}, ratio={ratio}")

    assert ratios == [2, 11, 101, 1001]
    assert k_norm_1 == Fraction(21, 2) and k20_norm == Fraction(401, 1048576)
    print()
    print("Conclusion: Unbounded normality ratios (2 -> 1001) in C^1([0,1]) prove finite")
    print("exact_numeric_verifier checks cannot validate non-normal Banach-algebra theorems.")


if __name__ == "__main__":
    main()
