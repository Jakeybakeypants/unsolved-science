from fractions import Fraction


def exact_union_area(squares):
    xs = sorted({x for sq in squares for x in (sq[0], sq[2])})
    ys = sorted({y for sq in squares for y in (sq[1], sq[3])})
    total = Fraction(0, 1)
    for i in range(len(xs) - 1):
        x_lo, x_hi = xs[i], xs[i + 1]
        dx = x_hi - x_lo
        if dx <= 0:
            continue
        for j in range(len(ys) - 1):
            y_lo, y_hi = ys[j], ys[j + 1]
            dy = y_hi - y_lo
            if dy <= 0:
                continue
            for sx1, sy1, sx2, sy2 in squares:
                if sx1 <= x_lo and x_hi <= sx2 and sy1 <= y_lo and y_hi <= sy2:
                    total += dx * dy
                    break
    return total


def are_disjoint(a, b, mode):
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b
    if mode == "interior":
        return ax2 <= bx1 or bx2 <= ax1 or ay2 <= by1 or by2 <= ay1
    if mode == "closed":
        return ax2 < bx1 or bx2 < ax1 or ay2 < by1 or by2 < ay1
    raise ValueError(f"Unknown mode: {mode}")


def exact_max_disjoint_area(squares, mode):
    n = len(squares)
    areas = [(sq[2] - sq[0]) * (sq[3] - sq[1]) for sq in squares]
    conflict = [0] * n
    for i in range(n):
        for j in range(i + 1, n):
            if not are_disjoint(squares[i], squares[j], mode):
                conflict[i] |= 1 << j
                conflict[j] |= 1 << i

    best = Fraction(0, 1)

    def backtrack(idx, used_mask, cur_area):
        nonlocal best
        if cur_area > best:
            best = cur_area
        if idx == n:
            return
        rem = Fraction(0, 1)
        for k in range(idx, n):
            if (conflict[k] & used_mask) == 0:
                rem += areas[k]
        if cur_area + rem <= best:
            return
        if (conflict[idx] & used_mask) == 0:
            backtrack(idx + 1, used_mask | (1 << idx), cur_area + areas[idx])
        backtrack(idx + 1, used_mask, cur_area)

    backtrack(0, 0, Fraction(0, 1))
    return best


def main():
    zero = Fraction(0, 1)
    half = Fraction(1, 2)
    one = Fraction(1, 1)

    # 1. Closed vs interior disjointness ambiguity on 2x2 unit-square tiling
    tiling_4 = [
        (zero, zero, half, half),
        (half, zero, one, half),
        (zero, half, half, one),
        (half, half, one, one),
    ]
    u1 = exact_union_area(tiling_4)
    open_max = exact_max_disjoint_area(tiling_4, "interior")
    closed_max = exact_max_disjoint_area(tiling_4, "closed")
    assert u1 == one
    assert open_max == Fraction(1, 1)
    assert closed_max == Fraction(1, 4)

    # 2. Minimum vs infimum non-attainment via eps-overlapping unit-area family
    eps = Fraction(1, 1000)
    s = (one + eps) / 2
    d = (one - eps) / 2
    overlap_4 = [
        (zero, zero, s, s),
        (d, zero, one, s),
        (zero, d, s, one),
        (d, d, one, one),
    ]
    u2 = exact_union_area(overlap_4)
    overlap_open = exact_max_disjoint_area(overlap_4, "interior")
    overlap_closed = exact_max_disjoint_area(overlap_4, "closed")
    assert u2 == one
    assert overlap_open == overlap_closed == s * s

    # 3. Finite-witness gaming: distinct unit-area rational families pass exact checks
    trivial_1 = [(zero, zero, one, one)]
    overlap_2 = [
        (zero, zero, Fraction(5, 7), Fraction(5, 7)),
        (Fraction(4, 7), Fraction(4, 7), Fraction(9, 7), Fraction(9, 7)),
    ]
    assert exact_union_area(trivial_1) == one
    assert exact_union_area(overlap_2) == one
    max_1 = exact_max_disjoint_area(trivial_1, "closed")
    max_2 = exact_max_disjoint_area(overlap_2, "closed")

    # 4. Rational-scaling trap for unit-area normalization
    raw_3 = [
        (zero, zero, one, one),
        (half, zero, Fraction(3, 2), one),
        (one, zero, Fraction(2, 1), one),
    ]
    u_raw_3 = exact_union_area(raw_3)
    assert u_raw_3 == Fraction(2, 1)

    print("=== MATH-10136 Spec Audit Quantitative Proof ===")
    print(f"[1] Disjointness ambiguity (2x2 tiling, union={u1}):")
    print(f"    interior-disjoint max area = {open_max} ({float(open_max):.6f})")
    print(f"    closed-disjoint max area   = {closed_max} ({float(closed_max):.6f})")
    print(f"    discrepancy factor         = {float(open_max / closed_max):.1f}x")
    print(f"[2] Non-attained infimum (eps={eps} overlap, union={u2}):")
    print(f"    max disjoint area          = {overlap_open} ({float(overlap_open):.8f}) > 1/4")
    print(f"[3] Finite exact-numeric witnesses (all union=1, zero approximation):")
    print(f"    1-square witness max       = {max_1} ({float(max_1):.6f})")
    print(f"    2-square witness max       = {max_2} ({float(max_2):.6f})")
    print(f"    4-square witness max       = {overlap_open} ({float(overlap_open):.6f})")
    print("    -> exact_numeric_verifier can only certify finite upper bounds, never a universal lower bound.")
    print(f"[4] Unit-area rational-scaling obstruction: 3 unit squares have union={u_raw_3};")
    print("    scaling to exact unit area requires 1/sqrt(2), which is irrational.")


if __name__ == "__main__":
    main()
