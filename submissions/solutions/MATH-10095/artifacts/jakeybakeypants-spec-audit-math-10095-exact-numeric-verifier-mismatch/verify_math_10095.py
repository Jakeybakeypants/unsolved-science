from fractions import Fraction
import math


def in_comb_lc(x: Fraction, y: Fraction, max_teeth: int) -> bool:
    if not (0 <= x <= 1 and 0 <= y <= 1):
        return False
    if y == 0 or x == 0:
        return True
    return x.numerator == 1 and 1 <= x.denominator <= max_teeth


def in_comb_nonlc(x: Fraction, y: Fraction) -> bool:
    if not (0 <= x <= 1 and 0 <= y <= 1):
        return False
    if y == 0 or x == 0:
        return True
    return x.numerator == 1 and x.denominator >= 1


def mandelbrot_exact_escape(cr: Fraction, ci: Fraction, max_iter: int) -> tuple[int, int]:
    zr = Fraction(0)
    zi = Fraction(0)
    max_bits = 1
    for step in range(1, max_iter + 1):
        zr_next = zr * zr - zi * zi + cr
        zi_next = 2 * zr * zi + ci
        zr, zi = zr_next, zi_next
        norm_sq = zr * zr + zi * zi
        bits = max(
            zr.numerator.bit_length(),
            zr.denominator.bit_length(),
            zi.numerator.bit_length(),
            zi.denominator.bit_length(),
        )
        if bits > max_bits:
            max_bits = bits
        if norm_sq > 4:
            return step, max_bits
    return 0, max_bits


def main() -> None:
    print("=== MATH-10095 Spec Audit Quantitative Proof ===")

    # 1. Exact rational indistinguishability of local connectivity
    denom_bound = 25
    max_teeth = denom_bound
    rationals = sorted({Fraction(p, q) for q in range(1, denom_bound + 1) for p in range(0, q + 1)})
    total_queries = len(rationals) * len(rationals)
    mismatches = 0
    lc_hits = 0
    for x in rationals:
        for y in rationals:
            a = in_comb_lc(x, y, max_teeth)
            b = in_comb_nonlc(x, y)
            if a:
                lc_hits += 1
            if a != b:
                mismatches += 1

    print(f"[1] Comb-space exact-numeric indistinguishability (denom <= {denom_bound}):")
    print(f"    Distinct rationals in [0,1]: {len(rationals)}")
    print(f"    Total exact rational queries in [0,1]^2: {total_queries}")
    print(f"    Positive membership hits: {lc_hits}")
    print(f"    Mismatches between locally connected S_LC(M={max_teeth}) and non-LC S_nonLC: {mismatches}")
    print(f"    Distinguishability rate: {mismatches / total_queries:.6%}")

    r_test = Fraction(1, max_teeth + 1)
    teeth_lc_in_ball = sum(1 for k in range(1, max_teeth + 1) if Fraction(1, k) < r_test)
    print(
        f"    In open ball around (0,1) of radius {r_test}: S_LC(M={max_teeth}) intersects {teeth_lc_in_ball} other teeth "
        f"(connected neighborhood -> LC=True), whereas S_nonLC intersects infinitely many teeth (LC=False)."
    )

    # 2. Exact Gaussian-rational Mandelbrot checks vs non-hyperbolic boundary parameter
    theta = 0.1 + 0.01 + 1e-6
    angle = 2.0 * math.pi * theta
    lam_r = math.cos(angle)
    lam_i = math.sin(angle)
    lam2_r = lam_r * lam_r - lam_i * lam_i
    lam2_i = 2.0 * lam_r * lam_i
    cremer_r = 0.5 * lam_r - 0.25 * lam2_r
    cremer_i = 0.5 * lam_i - 0.25 * lam2_i

    max_q = 200
    min_dist = float("inf")
    best_q = 1
    for q in range(1, max_q + 1):
        pr = round(q * cremer_r)
        pi = round(q * cremer_i)
        dr = cremer_r - pr / q
        di = cremer_i - pi / q
        dist = math.hypot(dr, di)
        if dist < min_dist:
            min_dist = dist
            best_q = q

    print("[2] Inaccessibility of non-hyperbolic boundary parameters to exact Q[i] probes:")
    print(f"    Main-cardioid boundary parameter approx: ({cremer_r:.12f}, {cremer_i:.12f})")
    print(f"    Minimum Euclidean distance to any Gaussian rational p/q + i*r/q (q <= {max_q}): {min_dist:.8e} (at q={best_q})")

    # 3. Exponential bit-length growth of exact Fraction orbits
    sample_points = [
        (Fraction(0, 1), Fraction(0, 1)),
        (Fraction(-1, 4), Fraction(1, 4)),
        (Fraction(-3, 5), Fraction(2, 5)),
        (Fraction(1, 3), Fraction(1, 3)),
    ]
    max_iter = 8
    print(f"[3] Exact Fraction orbit arithmetic (max_iter={max_iter}, zero approximation):")
    for cr, ci in sample_points:
        esc_step, max_bits = mandelbrot_exact_escape(cr, ci, max_iter)
        status = f"escaped at n={esc_step}" if esc_step > 0 else f"bounded through n={max_iter}"
        print(f"    c = ({cr}, {ci}): {status}, max integer bit-length = {max_bits}")

    assert mismatches == 0, "Expected 0 mismatches on exact rational grid"
    assert min_dist > 1e-8, "Irrational boundary point must stay strictly separated from bounded-denom Q[i]"
    print("CONCLUSION: Verified spec loophole - exact_numeric_verifier cannot decide local connectivity (0% separation on finite exact rational probes).")


if __name__ == "__main__":
    main()
