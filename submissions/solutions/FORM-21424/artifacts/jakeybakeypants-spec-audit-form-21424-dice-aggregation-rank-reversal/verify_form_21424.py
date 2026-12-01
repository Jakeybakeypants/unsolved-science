from fractions import Fraction


def scores(reference, prediction):
    counts = [(2 * len(r & p), len(r) + len(p)) for r, p in zip(reference, prediction, strict=True)]
    per_phase = tuple(Fraction(n, d) for n, d in counts)
    macro = sum(per_phase) / len(per_phase)
    pooled = Fraction(sum(n for n, d in counts), sum(d for n, d in counts))
    return per_phase, macro, pooled


def ejection_fraction(masks):
    ed, es = map(len, masks)
    return Fraction(ed - es, ed)


def main():
    # Each integer denotes one equal-volume voxel on a common spatial grid.
    # The two time points are labeled end-diastole and end-systole.
    reference = (set(range(120)), set(range(48)))
    moving = (set(range(90)) | set(range(120, 150)), set(range(36)) | set(range(120, 132)))
    fixed = set(range(42)) | set(range(48, 96))
    static = (fixed, fixed)
    a = scores(reference, moving)
    b = scores(reference, static)
    print(f'Moving: phase Dice {a[0][0]}, {a[0][1]}; macro {a[1]}; pooled {a[2]}')
    print(f'Static: phase Dice {b[0][0]}, {b[0][1]}; macro {b[1]}; pooled {b[2]}')
    print(f'Ejection fractions: reference {ejection_fraction(reference)}, moving {ejection_fraction(moving)}, static {ejection_fraction(static)}')
    assert a[1:] == (Fraction(3, 4), Fraction(3, 4))
    assert b[1:] == (Fraction(118, 161), Fraction(22, 29))
    assert a[1] > b[1] and a[2] < b[2]
    assert ejection_fraction(reference) == ejection_fraction(moving) == Fraction(3, 5)
    assert ejection_fraction(static) == 0
    print(f'Exact rank reversal: moving leads by {a[1] - b[1]} under macro Dice; static leads by {b[2] - a[2]} under pooled Dice.')


if __name__ == '__main__':
    main()
