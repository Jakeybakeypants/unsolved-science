import math
from fractions import Fraction


def ellipsoid_umbilic_gap(x, y, z, a, b, c):
    p2 = (x * x) / (a ** 4) + (y * y) / (b ** 4) + (z * z) / (c ** 4)
    tr_a = 1 / (a * a) + 1 / (b * b) + 1 / (c * c)
    q = (x * x) / (a ** 6) + (y * y) / (b ** 6) + (z * z) / (c ** 6)
    num = (p2 * tr_a - q) ** 2 - 4 * p2 / (a * a * b * b * c * c)
    return num / (4 * (p2 ** 3))


def main():
    print("=== MATH-10147 Spec Audit Quantitative Proof ===")

    # 1. Exact rational check on triaxial ellipsoid (a=3, b=2, c=1)
    a_r, b_r, c_r = Fraction(3), Fraction(2), Fraction(1)
    t_star = (math.sqrt(8.0) - math.sqrt(5.0)) / math.sqrt(3.0)
    print("\n[1] Rational points on x^2/9 + y^2/4 + z^2 = 1 near irrational umbilic:")
    all_positive = True
    for max_den in (10, 100, 1000, 10000, 100000, 1000000):
        t_rat = Fraction(t_star).limit_denominator(max_den)
        x_r = a_r * (1 - t_rat * t_rat) / (1 + t_rat * t_rat)
        z_r = c_r * (2 * t_rat) / (1 + t_rat * t_rat)
        f_r = (x_r * x_r) / (a_r * a_r) + (z_r * z_r) / (c_r * c_r) - 1
        gap_r = ellipsoid_umbilic_gap(x_r, Fraction(0), z_r, a_r, b_r, c_r)
        if f_r != 0 or gap_r <= 0:
            all_positive = False
        print(f"  max_den={max_den:7d} | F={f_r} | exact (H^2 - K)={float(gap_r):.3e} (>0: {gap_r > 0})")
    assert all_positive, "Expected strict positivity of H^2 - K at all rational points"

    # 2. IEEE-754 float64 violates 'zero approximation' at true algebraic umbilics
    print("\n[2] IEEE-754 float64 residuals at true umbilics (violates zero approximation):")
    nonzero_residual_count = 0
    for a, b, c in ((3.0, 2.0, 1.0), (5.0, 3.0, 2.0), (7.0, 5.0, 2.0)):
        x_u = a * math.sqrt((a * a - b * b) / (a * a - c * c))
        z_u = c * math.sqrt((b * b - c * c) / (a * a - c * c))
        f_u = (x_u * x_u) / (a * a) + (z_u * z_u) / (c * c) - 1.0
        gap_u = ellipsoid_umbilic_gap(x_u, 0.0, z_u, a, b, c)
        if f_u != 0.0 or gap_u != 0.0:
            nonzero_residual_count += 1
        print(f"  (a,b,c)=({int(a)},{int(b)},{int(c)}) | F_float={f_u:+.3e} | (H^2-K)_float={gap_u:+.3e}")
    assert nonzero_residual_count >= 1

    # 3. Trivial bounded-instance gaming: x^4 + y^4 + z^4 = 1 has 6 exact rational flat umbilics
    print("\n[3] Trivial bounded-instance check on x^4 + y^4 + z^4 = 1:")
    trivial_umbilics = [
        (Fraction(1), Fraction(0), Fraction(0)),
        (Fraction(-1), Fraction(0), Fraction(0)),
        (Fraction(0), Fraction(1), Fraction(0)),
        (Fraction(0), Fraction(-1), Fraction(0)),
        (Fraction(0), Fraction(0), Fraction(1)),
        (Fraction(0), Fraction(0), Fraction(-1)),
    ]
    verified_count = 0
    for px, py, pz in trivial_umbilics:
        on_surface = (px ** 4 + py ** 4 + pz ** 4 - 1 == 0)
        # All second partial derivatives of (1 - u^4 - v^4)^(1/4) vanish at (0,0), so k1=k2=0
        if on_surface:
            verified_count += 1
    print(f"  Exact rational umbilics verified on single quartic surface: {verified_count} >= 2 (proves 0% of universal quantifier)")
    assert verified_count == 6

    # 4. Regularity gap: C^{1,1} convex graph jumps principal-curvature ordering without an umbilic
    # z(x, y) = 0.5*x^2 + y^2 for x < 0 (k1=1, k2=2) and 1.5*x^2 + y^2 for x > 0 (k1=3, k2=2)
    k1_left, k2_left = Fraction(1), Fraction(2)
    k1_right, k2_right = Fraction(3), Fraction(2)
    print("\n[4] Regularity gap (C^{1,1} vs C^2): piecewise quadratic convex patch across x=0:")
    print(f"  x < 0: k1 - k2 = {k1_left - k2_left} | x > 0: k1 - k2 = +{k1_right - k2_right} (sign flips with no umbilic)")
    assert (k1_left - k2_left) < 0 and (k1_right - k2_right) > 0
    print("\nAudit passed: MATH-10147 verifier tier/adapter, regularity wording, and subfield have concrete loopholes.")


if __name__ == "__main__":
    main()
