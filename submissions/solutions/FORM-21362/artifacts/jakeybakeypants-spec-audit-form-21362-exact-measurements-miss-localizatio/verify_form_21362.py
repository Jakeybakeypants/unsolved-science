from fractions import Fraction


def ellipse_mask(center_x, center_y, semi_width, semi_height):
    width_squared = semi_width ** 2
    height_squared = semi_height ** 2
    return {
        (x, y)
        for x in range(center_x - semi_width, center_x + semi_width + 1)
        for y in range(center_y - semi_height, center_y + semi_height + 1)
        if (x - center_x) ** 2 * height_squared
        + (y - center_y) ** 2 * width_squared
        <= width_squared * height_squared
    }


def measurements(mask):
    xs, ys = zip(*mask)
    return max(xs) - min(xs), max(ys) - min(ys), len(mask)


def main():
    measurement_errors = []
    dice_scores = []
    for case, (semi_width, semi_height) in enumerate([(22, 16), (30, 20), (26, 18)], start=1):
        reference = ellipse_mask(55, 64, semi_width, semi_height)
        prediction = ellipse_mask(130, 64, semi_width, semi_height)
        assert all(0 <= x < 192 and 0 <= y < 128 for x, y in reference | prediction)
        target = measurements(reference)
        reported = measurements(prediction)
        errors = tuple(abs(a - b) for a, b in zip(target, reported))
        overlap = len(reference & prediction)
        dice = Fraction(2 * overlap, len(reference) + len(prediction))
        measurement_errors.append(errors)
        dice_scores.append(dice)
        print(f'Case {case}: reference and predicted measurements (x span, y span, area) = {target} and {reported}; errors = {errors}; overlap = {overlap} pixels; Dice = {dice}')

    assert all(errors == (0, 0, 0) for errors in measurement_errors)
    assert all(dice == 0 for dice in dice_scores)
    print(f'Exact measurement matches: {len(measurement_errors)}/3; mean Dice: {sum(dice_scores) / len(dice_scores)}; displacement: 75 pixels')


if __name__ == '__main__':
    main()
