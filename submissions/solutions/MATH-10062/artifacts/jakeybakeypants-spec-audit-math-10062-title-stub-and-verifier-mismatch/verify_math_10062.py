import math


def favard_length_numeric(measure_fn, num_angles=720):
    dtheta = math.pi / num_angles
    total = 0.0
    for k in range(num_angles):
        theta = (k + 0.5) * dtheta
        total += measure_fn(theta)
    return total * dtheta


def merge_intervals_length(intervals):
    if not intervals:
        return 0.0
    intervals.sort(key=lambda iv: iv[0])
    total = 0.0
    cur_lo, cur_hi = intervals[0]
    for lo, hi in intervals[1:]:
        if lo <= cur_hi:
            if hi > cur_hi:
                cur_hi = hi
        else:
            total += cur_hi - cur_lo
            cur_lo, cur_hi = lo, hi
    total += cur_hi - cur_lo
    return total


def garnett_cantor_squares(level):
    squares = [(0.0, 0.0)]
    side = 1.0
    for _ in range(level):
        step = 0.75 * side
        side *= 0.25
        next_squares = []
        for x, y in squares:
            next_squares.append((x, y))
            next_squares.append((x + step, y))
            next_squares.append((x, y + step))
            next_squares.append((x + step, y + step))
        squares = next_squares
    return squares, side


def garnett_favard_length(level, num_angles=120):
    squares, side = garnett_cantor_squares(level)
    dtheta = math.pi / num_angles
    total = 0.0
    for k in range(num_angles):
        theta = (k + 0.5) * dtheta
        c = math.cos(theta)
        s = math.sin(theta)
        dx_lo = side * c if c < 0.0 else 0.0
        dx_hi = side * c if c > 0.0 else 0.0
        dy_lo = side * s if s < 0.0 else 0.0
        dy_hi = side * s if s > 0.0 else 0.0
        intervals = []
        for x, y in squares:
            p0 = x * c + y * s
            intervals.append((p0 + dx_lo + dy_lo, p0 + dx_hi + dy_hi))
        total += merge_intervals_length(intervals)
    return total * dtheta, len(squares), side


def main():
    print("=== MATH-10062 Spec Audit Verification ===")
    print("1. Elementary compact sets (quantifier-collapse bypass for exact_numeric_verifier):")
    elem_cases = [
        ("Finite set (m=10)", 0.0, 0.0, lambda th: 0.0),
        ("Segment [0, 4]", 1.0, 8.0, lambda th: 4.0 * abs(math.cos(th))),
        ("Disk D(0, 1.5)", 1.5, 2.0 * math.pi * 1.5, lambda th: 3.0),
    ]
    for name, gamma_exact, favard_exact, proj_fn in elem_cases:
        favard_num = favard_length_numeric(proj_fn, num_angles=2000)
        err = abs(favard_num - favard_exact)
        equiv_holds = (gamma_exact == 0.0) == (favard_exact == 0.0)
        print(
            f"  {name:18s} | gamma={gamma_exact:.6f} | favard_exact={favard_exact:.6f} "
            f"| num_err={err:.2e} | equiv={equiv_holds}"
        )

    print("\n2. Finite-level approximants C_4^(n) of Garnett's 4-corner Cantor set:")
    print("   (Limit C_4 has gamma(C_4) = 0 and Favard(C_4) = 0, yet every C_4^(n) has both > 0)")
    for n in range(6):
        fav_n, count, side = garnett_favard_length(n, num_angles=120)
        area_n = count * (side ** 2)
        gamma_lb = math.sqrt(area_n / math.pi)
        print(
            f"  n={n} | squares={count:4d} | area={area_n:.6e} "
            f"| gamma_lower_bound={gamma_lb:.6f} > 0 | favard_approx={fav_n:.6f} > 0"
        )

    print("\n3. Spec Audit Summary:")
    print("  - Statement is a title-only stub omitting definitions and direction of implication.")
    print("  - Full 1967 conjecture is false (Jones-Murai 1988); H^1<inf case is proved (David 1998).")
    print("  - Criteria allow exact_numeric_verifier as an OR alternative to Lean 4 / Coq,")
    print("    enabling finite elementary checks while failing on universal compact sets.")


if __name__ == "__main__":
    main()
