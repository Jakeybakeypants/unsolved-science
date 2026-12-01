from fractions import Fraction
import math


def pow_mean_ratios_6th(x):
    n = len(x)
    m2_sq = sum(xi * xi for xi in x) / n
    m2c_sq = sum((1 - xi) * (1 - xi) for xi in x) / n
    lhs_6 = (m2_sq / m2c_sq) ** 3

    m3_cb = sum(xi * xi * xi for xi in x) / n
    m3c_cb = sum((1 - xi) * (1 - xi) * (1 - xi) for xi in x) / n
    rhs_6 = (m3_cb / m3c_cb) ** 2
    return lhs_6, rhs_6


def main():
    print("=== FORM-21321 Spec Audit Quantitative Repro ===")

    # 1. Finite-dimension / finite-grid bypass under exact_numeric_verifier:
    # Candidate Ky Fan power-mean extension on (0, 1/2]^n:
    #   M_2(x)/M_2(1-x) <= M_3(x)/M_3(1-x)
    # Tested exhaustively on a rational grid for n=2 and n=3:
    grid = [Fraction(k, 20) for k in range(1, 11)]

    n2_checked = 0
    n2_violations = 0
    for i in range(len(grid)):
        for j in range(i, len(grid)):
            n2_checked += 1
            lhs_6, rhs_6 = pow_mean_ratios_6th((grid[i], grid[j]))
            if lhs_6 > rhs_6:
                n2_violations += 1

    n3_checked = 0
    n3_violations = 0
    for i in range(len(grid)):
        for j in range(i, len(grid)):
            for k in range(j, len(grid)):
                n3_checked += 1
                lhs_6, rhs_6 = pow_mean_ratios_6th((grid[i], grid[j], grid[k]))
                if lhs_6 > rhs_6:
                    n3_violations += 1

    print(f"[1] Finite grid test (exact Fraction): n=2 checked={n2_checked}, violations={n2_violations}")
    print(f"[1] Finite grid test (exact Fraction): n=3 checked={n3_checked}, violations={n3_violations}")

    # Exact rational counterexamples in n=4 and n=100:
    x_n4 = (Fraction(1, 2), Fraction(1, 2), Fraction(1, 2), Fraction(1, 100))
    lhs_n4, rhs_n4 = pow_mean_ratios_6th(x_n4)
    print(
        f"[1] Counterexample n=4 {tuple(str(v) for v in x_n4)}: "
        f"LHS^6={float(lhs_n4):.6f} > RHS^6={float(rhs_n4):.6f} "
        f"(exact diff={float(lhs_n4 - rhs_n4):.6f}, valid={lhs_n4 <= rhs_n4})"
    )

    x_n100 = (Fraction(1, 2),) * 99 + (Fraction(1, 100),)
    lhs_n100, rhs_n100 = pow_mean_ratios_6th(x_n100)
    print(
        f"[1] Counterexample n=100 (99x 1/2, 1x 1/100): "
        f"LHS^6={float(lhs_n100):.6f} > RHS^6={float(rhs_n100):.6f} "
        f"(exact diff={float(lhs_n100 - rhs_n100):.6f}, valid={lhs_n100 <= rhs_n100})"
    )

    # 2. Irrationality obstruction for direct exact-numeric evaluation:
    x_rat = (Fraction(1, 6), Fraction(1, 3), Fraction(1, 2))
    prod_x = x_rat[0] * x_rat[1] * x_rat[2]
    prod_c = (1 - x_rat[0]) * (1 - x_rat[1]) * (1 - x_rat[2])
    ratio_cubed = prod_x / prod_c
    is_cube = round(ratio_cubed.denominator ** (1 / 3)) ** 3 == ratio_cubed.denominator
    print(
        f"[2] Irrationality at rational x=(1/6, 1/3, 1/2): "
        f"(G_3(x)/G_3(1-x))^3 = {ratio_cubed}, rational_cube_root={is_cube}"
    )

    # 3. IEEE-754 float64 precision collapse near symmetry:
    delta_f = 2.0 ** -30
    delta_q = Fraction(1, 2 ** 30)
    x_q = (Fraction(1, 4) - delta_q, Fraction(1, 4) + delta_q)
    g2_sq_q = x_q[0] * x_q[1]
    gc2_sq_q = (1 - x_q[0]) * (1 - x_q[1])
    exact_g_ratio_sq = g2_sq_q / gc2_sq_q
    exact_a_ratio_sq = Fraction(1, 9)
    exact_gap_sq = exact_a_ratio_sq - exact_g_ratio_sq

    xf = (0.25 - delta_f, 0.25 + delta_f)
    g_f = math.sqrt(xf[0] * xf[1])
    gc_f = math.sqrt((1.0 - xf[0]) * (1.0 - xf[1]))
    a_f = 0.5 * (xf[0] + xf[1])
    ac_f = 0.5 * ((1.0 - xf[0]) + (1.0 - xf[1]))
    reversed_passes_float64 = (a_f / ac_f) <= (g_f / gc_f)

    print(
        f"[3] Exact vs float64 at x=(1/4 - 2^-30, 1/4 + 2^-30): "
        f"exact (A/Ac)^2 - (G/Gc)^2 = {float(exact_gap_sq):.3e} > 0, "
        f"float64 reversed claim (A/Ac <= G/Gc) returns {reversed_passes_float64}"
    )


if __name__ == "__main__":
    main()
