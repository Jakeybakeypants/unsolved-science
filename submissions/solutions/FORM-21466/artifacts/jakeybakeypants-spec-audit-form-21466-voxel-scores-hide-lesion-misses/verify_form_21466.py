from fractions import Fraction


def components(mask):
    remaining = set(mask)
    while remaining:
        seed = remaining.pop()
        component = {seed}
        stack = [seed]
        while stack:
            x, y, z = stack.pop()
            for dx, dy, dz in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
                neighbor = (x + dx, y + dy, z + dz)
                if neighbor in remaining:
                    remaining.remove(neighbor)
                    component.add(neighbor)
                    stack.append(neighbor)
        yield component


def voxel_scores(prediction, reference, volume):
    tp = len(prediction & reference)
    fp = len(prediction - reference)
    fn = len(reference - prediction)
    tn = volume - tp - fp - fn
    return (tp, fp, fn, tn), Fraction(2 * tp, 2 * tp + fp + fn), Fraction(tp, tp + fp + fn)


def lesion_recall(prediction, lesions):
    predicted_components = list(components(prediction))
    hits = sum(any(2 * len(lesion & candidate) >= len(lesion) for candidate in predicted_components) for lesion in lesions)
    return Fraction(hits, len(lesions))


def main():
    side = 40
    large_lesion = {(x, y, z) for x in range(2, 18) for y in range(2, 18) for z in range(2, 18)}
    small_lesions = {(x, y, 32) for x in (24, 29, 34) for y in (24, 29, 34)}
    reference = large_lesion | small_lesions
    boundary_patch = {(2, y, z) for y in range(2, 5) for z in range(2, 5)}
    preserve_all = reference - boundary_patch
    miss_nine = large_lesion
    lesions = list(components(reference))
    assert sorted(map(len, lesions)) == [1] * 9 + [4096]
    scores_a = voxel_scores(preserve_all, reference, side ** 3)
    scores_b = voxel_scores(miss_nine, reference, side ** 3)
    recall_a = lesion_recall(preserve_all, lesions)
    recall_b = lesion_recall(miss_nine, lesions)
    assert scores_a == scores_b == ((4096, 0, 9, 59895), Fraction(8192, 8201), Fraction(4096, 4105))
    assert (recall_a, recall_b) == (Fraction(1), Fraction(1, 10))
    for label, scores, recall in (('Preserve all lesions', scores_a, recall_a), ('Miss nine lesions', scores_b, recall_b)):
        counts, dice, iou = scores
        print(f'{label}: (TP, FP, FN, TN)={counts}; Dice={dice}; IoU={iou}; lesion recall={recall}')
    print(f'Exact voxel-score tie; lesion recall gap={recall_a - recall_b} (90 percentage points)')


if __name__ == '__main__':
    main()
