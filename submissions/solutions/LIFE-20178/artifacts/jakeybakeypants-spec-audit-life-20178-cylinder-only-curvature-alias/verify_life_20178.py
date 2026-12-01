from fractions import Fraction
from math import exp


def descriptors(k1, k2):
    # Curvatures are expressed in inverse micrometres.
    return k1 + k2, max(abs(k1), abs(k2))


def response(logit):
    return 1 / (1 + exp(-float(logit)))


def design_rank(rows):
    if any(a * d != b * c for a, b in rows for c, d in rows):
        return 2
    return int(any(a or b for a, b in rows))


def main():
    flat = (Fraction(0), Fraction(0))
    radii = [Fraction(1, 4), Fraction(1, 2), Fraction(1), Fraction(2), Fraction(4)]
    cylinders = [(1 / r, Fraction(0)) for r in radii]
    rows = [descriptors(*shape) for shape in [flat] + cylinders]
    errors = [abs(response(a) - response(b)) for a, b in rows]
    sphere = descriptors(Fraction(1), Fraction(1))
    rank_before = design_rank(rows)
    rank_after = design_rank(rows + [sphere])
    p_sum, p_max = map(response, sphere)
    gap = abs(p_sum - p_max)
    assert rank_before == 1 and max(errors) == 0
    assert rank_after == 2 and gap > 0.14
    print(f'Plane plus five cylinder radii: design rank {rank_before}/2, maximum prediction gap {max(errors):.6f}')
    print(f'One-micrometre-radius sphere: response {p_sum:.6f} for curvature sum, {p_max:.6f} for maximum absolute curvature')
    print(f'Sphere prediction gap: {100 * gap:.3f} percentage points; augmented design rank {rank_after}/2')


if __name__ == '__main__':
    main()
