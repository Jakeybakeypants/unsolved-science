from fractions import Fraction
from itertools import product


def main():
    shape = (30, 20, 20)
    spacing_mm = (5, 1, 1)
    grid = set(product(*(range(n) for n in shape)))
    yz = tuple(product(range(shape[1]), range(shape[2])))

    def mask(slices):
        return {(x, y, z) for x in slices for y, z in yz}

    truth = mask(range(2, 22))
    near = mask(range(3, 23))
    distant = mask(set(range(2, 21)) | {29})

    def confusion(pred):
        return (len(truth & pred), len(pred - truth),
                len(truth - pred), len(grid - (truth | pred)))

    def dice(counts):
        tp, fp, fn, _ = counts
        return Fraction(2 * tp, 2 * tp + fp + fn)

    def directed_distance_mm(a, b):
        ax = {x for x, _, _ in a}
        bx = {x for x, _, _ in b}
        assert a == mask(ax) and b == mask(bx)
        # Every occupied slice has the same complete y-z footprint.
        # A nearest voxel can always match y and z, so only x contributes.
        return spacing_mm[0] * max(min(abs(x - q) for q in bx) for x in ax)

    def hausdorff_mm(pred):
        return max(directed_distance_mm(pred, truth), directed_distance_mm(truth, pred))

    near_counts = confusion(near)
    distant_counts = confusion(distant)
    assert near_counts == distant_counts == (7600, 400, 400, 3600)
    assert dice(near_counts) == dice(distant_counts) == Fraction(19, 20)
    near_mm = hausdorff_mm(near)
    distant_mm = hausdorff_mm(distant)
    assert (near_mm, distant_mm) == (5, 40)
    illustrative_limit_mm = 10
    assert near_mm <= illustrative_limit_mm < distant_mm
    print(f'Both predictions: TP, FP, FN, TN = {near_counts}; exact Dice = {dice(near_counts)}')
    print(f'Physical voxel-center Hausdorff distance: near = {near_mm} mm, distant = {distant_mm} mm')
    print(f'Illustrative {illustrative_limit_mm} mm limit: near passes, distant fails despite identical exact overlap')


if __name__ == '__main__':
    main()
