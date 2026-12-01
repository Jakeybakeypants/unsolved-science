from collections import Counter
from math import dist


def dice(left, right):
    return 2 * len(left & right) / (len(left) + len(right))


def centroid(mask):
    return tuple(sum(axis) / len(mask) for axis in zip(*mask))


def ellipsoid(center_z):
    return {
        (x, y, center_z + z)
        for x in range(-6, 7)
        for y in range(-4, 5)
        for z in range(-2, 3)
        if (x / 6) ** 2 + (y / 4) ** 2 + (z / 2) ** 2 <= 1
    }


def score(reference, prediction):
    foreground = dice(set().union(*reference), set().union(*prediction))
    counts = Counter(centroid(mask) for mask in prediction)
    hits = sum((Counter(centroid(mask) for mask in reference) & counts).values())
    localization_recall = hits / len(reference)
    # Exhaust all one-to-one assignments for this two-disc fixture.
    first, second = reference
    if len(prediction) == 2:
        a, b = prediction
        instance_dice = max(dice(first, a) + dice(second, b),
                            dice(first, b) + dice(second, a)) / 2
    else:
        merged, = prediction
        instance_dice = max(dice(first, merged), dice(second, merged)) / 2
    return foreground, localization_recall, instance_dice


def main():
    reference = (ellipsoid(10), ellipsoid(30))
    correct = reference
    merged = (set().union(*reference),)
    correct_scores = score(reference, correct)
    merged_scores = score(reference, merged)
    assert correct_scores == (1.0, 1.0, 1.0)
    assert merged_scores == (1.0, 0.0, 1 / 3)
    offsets = [dist(centroid(mask), centroid(merged[0])) for mask in reference]
    assert offsets == [10.0, 10.0]
    for name, prediction, scores in (('correct', correct, correct_scores),
                                     ('merged', merged, merged_scores)):
        foreground, recall, instance = scores
        print(f'{name}: predicted_discs={len(prediction)}, foreground_Dice={foreground:.6f}, '
              f'exact_centroid_recall={recall:.6f}, matched_instance_Dice={instance:.6f}')
    print(f'Merged centroid distance to each reference center at 1 mm spacing: {offsets} mm')


if __name__ == '__main__':
    main()
