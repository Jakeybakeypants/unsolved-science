from fractions import Fraction


def observe(image, side):
    width = 2 * side
    return tuple(
        Fraction(sum(image[(2 * r + dr) * width + 2 * c + dc]
                     for dr in range(2) for dc in range(2)), 4)
        for r in range(side) for c in range(side)
    )


def mse(a, b):
    assert len(a) == len(b)
    return Fraction(sum((u - v) ** 2 for u, v in zip(a, b)), len(a))


def main():
    side = 8
    width = 2 * side
    target = tuple(range(64, 128))
    midpoint = tuple(target[(r // 2) * side + c // 2]
                     for r in range(width) for c in range(width))
    detail = tuple(64 * (-1) ** (r + c)
                   for r in range(width) for c in range(width))
    truth_a = tuple(p + d for p, d in zip(midpoint, detail))
    truth_b = tuple(p - d for p, d in zip(midpoint, detail))
    candidates = (truth_a, truth_b, midpoint)
    assert all(0 <= pixel <= 255 for image in candidates for pixel in image)
    residuals = tuple(mse(observe(image, side), target) for image in candidates)
    assert residuals == (0, 0, 0)
    separation = mse(truth_a, truth_b)
    lower_bound = separation / 4
    assert separation == 16384
    assert mse(midpoint, truth_a) == mse(midpoint, truth_b) == lower_bound == 4096
    print('Exact observation MSE for truth A, truth B, and midpoint:', *(str(x) for x in residuals))
    print('High-resolution MSE of candidate A if B is the truth:', separation)
    print('Tight worst-case high-resolution MSE over the two truths:', lower_bound)
    print('Reason: mean MSE to the two truths equals MSE to their midpoint plus', lower_bound)
    print('This tests the stated specification, not an implemented verifier.')


if __name__ == '__main__':
    main()
