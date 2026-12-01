from fractions import Fraction
from itertools import combinations


def uncapped(point):
    x, y = point
    return x + 1, -y


def capped(point, cap):
    x, y = point
    return min(x + 1, cap), -y


def distance_squared(first, second):
    return sum((a - b) ** 2 for a, b in zip(first, second))


def in_domain(point):
    return all(coordinate >= 0 for coordinate in point)


def main():
    samples = [(Fraction(i, 4), Fraction(i % 7, 3)) for i in range(65)]
    cap = max(x for x, _ in samples) + 2
    uncapped_values = [uncapped(point) for point in samples]
    capped_values = [capped(point, cap) for point in samples]
    max_gap = max(distance_squared(a, b) for a, b in zip(uncapped_values, capped_values))
    assert max_gap == 0

    witness = (cap, Fraction(0))
    capped_residual = distance_squared(capped(witness, cap), witness)
    uncapped_residual = distance_squared(uncapped(witness), witness)
    assert capped_residual == 0
    assert uncapped_residual == 1

    points = samples + [witness]
    for outputs in (uncapped_values + [uncapped(witness)], capped_values + [capped(witness, cap)]):
        assert any(not in_domain(output) for output in outputs)
        for point, output in zip(points, outputs):
            assert in_domain(tuple((a + b) / 2 for a, b in zip(point, output)))
        for (first, first_image), (second, second_image) in combinations(zip(points, outputs), 2):
            assert distance_squared(first_image, second_image) <= distance_squared(first, second)

    print(f'Exact sample count: {len(samples)}')
    print(f'Maximum squared output difference on the transcript: {max_gap}')
    print(f'Off-transcript point: ({witness[0]}, {witness[1]})')
    print(f'Capped map squared fixed-point residual at that point: {capped_residual}')
    print(f'Uncapped map squared fixed-point residual at that point: {uncapped_residual}')
    print('Uncapped map global squared residual is 1 + 4*y^2, with minimum 1 at y = 0.')


if __name__ == '__main__':
    main()
