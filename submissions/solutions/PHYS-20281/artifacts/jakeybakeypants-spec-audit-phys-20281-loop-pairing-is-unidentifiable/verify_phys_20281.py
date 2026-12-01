from collections import Counter
from fractions import Fraction
from itertools import permutations


def arm(edge, direction, sign):
    return frozenset((edge + direction * d, 10 + sign * ((d * d + 15) // 16))
                     for d in range(1, 9))


def render(loops):
    return Counter(pixel for loop in loops for pixel in loop)


def mask_f1(a, b):
    return Fraction(2 * len(a & b), len(a) + len(b))


def iou(a, b):
    return Fraction(len(a & b), len(a | b))


def matched_instances(prediction, truth):
    return max(sum(iou(a, b) >= Fraction(1, 2) for a, b in zip(prediction, order))
               for order in permutations(truth))


def main():
    trunk = frozenset((x, 10) for x in range(8, 13))
    left = [arm(8, -1, sign) for sign in (1, -1)]
    right = [arm(12, 1, sign) for sign in (1, -1)]
    worlds = [tuple(left[i] | trunk | right[i ^ swap] for i in range(2))
              for swap in range(2)]
    image_a, image_b = map(render, worlds)
    all_pixels = [(x, y) for x in range(21) for y in range(21)]
    delta = max(abs(image_a[p] - image_b[p]) for p in all_pixels)
    shared_mask = {p for p in all_pixels if image_a[p] > 0}
    scores = [mask_f1(shared_mask, set(image)) for image in (image_a, image_b)]
    cross_ious = [[iou(a, b) for b in worlds[1]] for a in worlds[0]]
    matches = [[matched_instances(a, b) for b in worlds] for a in worlds]
    assert delta == 0 and image_a == image_b
    assert len(shared_mask) == 37 and sum(image_a.values()) == 42
    assert scores == [1, 1]
    assert frozenset(worlds[0]) != frozenset(worlds[1])
    assert all(value == Fraction(13, 29) for row in cross_ious for value in row)
    assert matches == [[2, 0], [0, 2]]
    print(f'Maximum intensity difference over 441 pixels: {delta}')
    print(f'Identical foreground: {len(shared_mask)} pixels, {sum(image_a.values())} intensity units')
    print(f'Shared mask F1 against worlds A and B: {scores[0]}, {scores[1]}')
    print('Cross-world IoU for every pair of instances: 13/29')
    print(f'One-to-one matches at IoU >= 1/2 (rows prediction A/B, columns truth A/B): {matches}')
    print('A single image-only output cannot exactly equal both unordered instance sets.')


if __name__ == '__main__':
    main()
