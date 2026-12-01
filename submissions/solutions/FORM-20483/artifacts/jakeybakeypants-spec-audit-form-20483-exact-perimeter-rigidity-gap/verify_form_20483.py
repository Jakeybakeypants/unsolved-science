from fractions import Fraction


def length(interval):
    lo, hi = interval
    return hi - lo


def difference_length(a, b):
    overlap = max(0, min(a[1], b[1]) - max(a[0], b[0]))
    return length(a) + length(b) - 2 * overlap


def perimeter(slabs):
    # Each slab has unit width. The vertical seam contributes the
    # symmetric difference of the two traces, not both trace lengths.
    return (2 * len(slabs) + length(slabs[0]) + length(slabs[-1])
            + sum(difference_length(a, b) for a, b in zip(slabs, slabs[1:])))


def centered(slabs):
    return tuple((-Fraction(length(i), 2), Fraction(length(i), 2)) for i in slabs)


def translation_error(candidate, reference, shift):
    return sum(difference_length(a, (b[0] + shift, b[1] + shift))
               for a, b in zip(candidate, reference))


def best_translation_error(candidate, reference):
    # Overlap is piecewise linear in the real shift, with breakpoints
    # at endpoint alignments. Unbounded tails have zero overlap.
    shifts = {x - y for a, b in zip(candidate, reference) for x in a for y in b}
    return min(translation_error(candidate, reference, t) for t in shifts)


def main():
    nonrigid = ((-1, 1), (-1, 3))
    symmetral = centered(nonrigid)
    translate = tuple((lo + 2, hi + 2) for lo, hi in symmetral)
    for label, candidate, expected_error in (
        ('genuine translate', translate, 0),
        ('nontranslate', nonrigid, 2),
    ):
        profile = tuple(map(length, candidate))
        assert profile == (2, 4)
        assert centered(candidate) == symmetral
        assert perimeter(candidate) == perimeter(symmetral) == 12
        error = best_translation_error(candidate, symmetral)
        assert error == expected_error
        print(f'{label}: fiber lengths {profile}, area {sum(profile)}, '
              f'perimeter {perimeter(candidate)}, Steiner deficit 0, '
              f'minimum symmetric-difference area over all vertical shifts {error}')
    print('Exact perimeter equality and the full fiber-length profile do not distinguish these two rigidity outcomes.')


if __name__ == '__main__':
    main()
