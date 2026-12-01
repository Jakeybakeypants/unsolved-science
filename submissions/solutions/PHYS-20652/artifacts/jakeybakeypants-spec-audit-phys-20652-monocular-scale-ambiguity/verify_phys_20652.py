from fractions import Fraction

FOCAL_PX = 1000
POINTS_MM = ((0, 0), (20, 0), (0, 40), (20, 40))
ALARM_MM = 5


def observations(scale):
    depth = 2000 * scale
    return tuple(
        tuple((Fraction(FOCAL_PX * (scale * x + shift), depth),
               Fraction(FOCAL_PX * scale * y, depth))
              for x, y in POINTS_MM)
        for shift in (0, 2 * scale)
    )


def estimate(frames):
    first, second = frames
    flow = sum(b[0] - a[0] for a, b in zip(first, second)) / len(first)
    return flow, flow * Fraction(2000, FOCAL_PX)


def main():
    near = observations(1)
    far = observations(5)
    assert near == far
    assert estimate(near) == estimate(far) == (1, 2)
    flow, prediction = estimate(near)
    truths = (2, 10)
    print('All projected feature coordinates match exactly in both frames.')
    print(f'Pixel absolute error: zero-motion baseline = 1 px, tracker = {abs(flow - 1)} px')
    for truth in truths:
        error = abs(prediction - truth)
        assert error < truth
        print(f'True displacement {truth} mm: baseline error {truth} mm, tracker error {error} mm; true alarm = {truth >= ALARM_MM}, predicted alarm = {prediction >= ALARM_MM}')
    lower_bound = Fraction(truths[1] - truths[0], 2)
    midpoint = Fraction(sum(truths), 2)
    assert max(abs(midpoint - truth) for truth in truths) == lower_bound == 4
    assert sum((prediction >= ALARM_MM) != (truth >= ALARM_MM) for truth in truths) == 1
    print(f'Identical inputs force a common estimate. By the triangle inequality, its worst-case error is at least {lower_bound} mm; the midpoint attains this bound.')
    print('At the 5 mm alarm threshold, any deterministic decision from these inputs misclassifies one of the two scenes.')


if __name__ == '__main__':
    main()
