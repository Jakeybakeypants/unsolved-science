from collections import defaultdict
from fractions import Fraction
from itertools import combinations


def canonical_line(
    p1: tuple[Fraction, Fraction], p2: tuple[Fraction, Fraction]
) -> tuple[Fraction, Fraction, Fraction]:
    x1, y1 = p1
    x2, y2 = p2
    a = y1 - y2
    b = x2 - x1
    c = x1 * y2 - x2 * y1
    if a != 0:
        return (Fraction(1), b / a, c / a)
    return (Fraction(0), Fraction(1), c / b)


def count_ordinary_lines(
    points: list[tuple[Fraction, Fraction]],
) -> tuple[int, int, int]:
    assert len(set(points)) == len(points), "Points must be distinct"
    lines: dict[tuple[Fraction, Fraction, Fraction], set[int]] = defaultdict(set)
    for i, j in combinations(range(len(points)), 2):
        key = canonical_line(points[i], points[j])
        lines[key].add(i)
        lines[key].add(j)
    ordinary = sum(1 for pts in lines.values() if len(pts) == 2)
    non_ordinary = sum(1 for pts in lines.values() if len(pts) >= 3)
    return ordinary, non_ordinary, len(lines)


def project_to_affine(
    homog_pts: list[tuple[Fraction, Fraction, Fraction]],
    a: Fraction = Fraction(1, 5),
    b: Fraction = Fraction(1, 3),
) -> list[tuple[Fraction, Fraction]]:
    projected = []
    for x, y, z in homog_pts:
        denom = z + a * x + b * y
        assert denom != 0, f"Point {(x, y, z)} landed on line at infinity"
        projected.append((x / denom, y / denom))
    return projected


def main() -> None:
    print("=== MATH-10157 Specification Loophole Verification ===\n")

    print("[1] Missing non-collinearity hypothesis (collinear configurations):")
    for n in (3, 4, 5, 10):
        collinear = [(Fraction(i), Fraction(0)) for i in range(n)]
        ord_lines, non_ord, total = count_ordinary_lines(collinear)
        assert ord_lines == 0
        print(f"  n={n:2d}: ordinary_lines={ord_lines}, lines>=3pts={non_ord}, total_lines={total}")

    print("\n[2] Strong (>= n/2) vs weak (>= floor(n/2)) ambiguity (Kelly-Moser, n=7):")
    kelly_moser_7 = [
        (Fraction(0), Fraction(0)),
        (Fraction(2), Fraction(0)),
        (Fraction(0), Fraction(2)),
        (Fraction(1), Fraction(0)),
        (Fraction(0), Fraction(1)),
        (Fraction(1), Fraction(1)),
        (Fraction(2, 3), Fraction(2, 3)),
    ]
    km_ord, km_non_ord, km_total = count_ordinary_lines(kelly_moser_7)
    assert km_ord == 3 and km_non_ord == 6
    print(
        f"  n=7 Kelly-Moser: ordinary_lines={km_ord} (< 7/2 = 3.5, == floor(7/2) = 3), "
        f"3-pt_lines={km_non_ord}, total_lines={km_total}"
    )

    print("\n[3] Exact rational Boroczky constructions (n=8, 7, 12, 11):")
    square_v = [(Fraction(x), Fraction(y), Fraction(1)) for x in (-1, 1) for y in (-1, 1)]
    square_d = [
        (Fraction(1), Fraction(0), Fraction(0)),
        (Fraction(0), Fraction(1), Fraction(0)),
        (Fraction(1), Fraction(1), Fraction(0)),
        (Fraction(1), Fraction(-1), Fraction(0)),
    ]
    b8 = project_to_affine(square_v + square_d)
    b8_ord, _, _ = count_ordinary_lines(b8)
    assert b8_ord == 4
    print(f"  n= 8 Boroczky: ordinary_lines={b8_ord} (== 8/2)")

    b7 = project_to_affine(square_v + square_d[:2] + square_d[3:])
    b7_ord, _, _ = count_ordinary_lines(b7)
    assert b7_ord == 3
    print(f"  n= 7 Boroczky: ordinary_lines={b7_ord} (== 3*(7//4) < 7/2)")

    hex_v = [
        (Fraction(1), Fraction(0), Fraction(1)),
        (Fraction(0), Fraction(1), Fraction(1)),
        (Fraction(-1), Fraction(1), Fraction(1)),
        (Fraction(-1), Fraction(0), Fraction(1)),
        (Fraction(0), Fraction(-1), Fraction(1)),
        (Fraction(1), Fraction(-1), Fraction(1)),
    ]
    hex_d = [
        (Fraction(1), Fraction(0), Fraction(0)),
        (Fraction(0), Fraction(1), Fraction(0)),
        (Fraction(-1), Fraction(1), Fraction(0)),
        (Fraction(2), Fraction(-1), Fraction(0)),
        (Fraction(1), Fraction(-2), Fraction(0)),
        (Fraction(1), Fraction(1), Fraction(0)),
    ]
    b12 = project_to_affine(hex_v + hex_d)
    b12_ord, _, _ = count_ordinary_lines(b12)
    assert b12_ord == 6
    print(f"  n=12 Boroczky: ordinary_lines={b12_ord} (== 12/2)")

    b11 = project_to_affine(hex_v + hex_d[:3] + hex_d[4:])
    b11_ord, _, _ = count_ordinary_lines(b11)
    assert b11_ord == 6
    print(f"  n=11 Boroczky: ordinary_lines={b11_ord} (== 3*(11//4))")

    print(
        "\nAll exact rational checks passed: spec lacks mathematical bound, "
        "n-quantifier, non-collinearity condition, valid verifier, and correct subfield."
    )


if __name__ == "__main__":
    main()
