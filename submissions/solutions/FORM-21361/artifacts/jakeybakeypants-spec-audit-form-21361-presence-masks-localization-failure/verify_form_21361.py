from fractions import Fraction


def area(box):
    x1, y1, x2, y2 = box
    return (x2 - x1) * (y2 - y1)


def iou(first, second):
    width = max(0, min(first[2], second[2]) - max(first[0], second[0]))
    height = max(0, min(first[3], second[3]) - max(first[1], second[1]))
    intersection = width * height
    return Fraction(intersection, area(first) + area(second) - intersection)


def average_precision(matches, positive_count):
    true_positives = 0
    precision_sum = Fraction(0)
    for rank, matched in enumerate(matches, start=1):
        if matched:
            true_positives += 1
            precision_sum += Fraction(true_positives, rank)
    return precision_sum / positive_count


def main():
    # Each row is a frame with one scored drone prediction at most.
    # A missing reference box means the frame contains a bird and no drone.
    frames = [
        (97, (2, 2, 12, 12)),
        (82, (20, 5, 30, 15)),
        (66, (5, 25, 15, 35)),
        (41, None),
        (19, None),
    ]
    ranked = sorted(frames, key=lambda row: row[0], reverse=True)
    positives = sum(reference is not None for _, reference in ranked)
    fixed_box = (80, 80, 90, 90)
    threshold = Fraction(1, 2)
    presence_ap = average_precision([ref is not None for _, ref in ranked], positives)
    for label, use_reference in [('perfect localization', True), ('fixed box', False)]:
        overlaps = [iou(ref if use_reference and ref is not None else fixed_box, ref)
                    if ref is not None else Fraction(0) for _, ref in ranked]
        matches = [overlap >= threshold for overlap in overlaps]
        detection_ap = average_precision(matches, positives)
        recall = Fraction(sum(matches), positives)
        expected = int(use_reference)
        assert presence_ap == 1 and detection_ap == recall == expected
        print(f'{label}: presence AP={presence_ap}, localization AP@1/2={detection_ap}, localization recall@1/2={recall}')
        print('  IoU on drone frames:', ', '.join(str(value) for value in overlaps[:positives]))


if __name__ == '__main__':
    main()
