from itertools import permutations
from math import lcm


def main():
    cutoff = 6
    epsilon_denominator = 2 * cutoff
    radius = lcm(*range(1, cutoff + 1))
    ball = range(-radius, radius + 1)

    # Below the cutoff, one disagreement already exceeds epsilon.
    assert all(epsilon_denominator > degree for degree in range(1, cutoff + 1))
    # Exact local multiplication forces phi(k) = phi(1)^k for 0 <= k <= radius.
    # Enumerate every possible phi(1) and test the forced collision at radius.
    checked = 0
    for degree in range(1, cutoff + 1):
        for generator in permutations(range(degree)):
            checked += 1
            for point in range(degree):
                image = point
                for _ in range(radius):
                    image = generator[image]
                assert image == point
    assert checked == 873

    # Above the cutoff, use cyclic shifts of a set of size 2 * radius + 1.
    degree = 2 * radius + 1
    shifts = {a: tuple((point + a) % degree for point in range(degree)) for a in ball}
    assert shifts[0] == tuple(range(degree))
    max_product_errors = 0
    min_separation = degree
    for a in ball:
        for b in ball:
            if a + b in ball:
                errors = sum(shifts[a][shifts[b][point]] != shifts[a + b][point] for point in range(degree))
                max_product_errors = max(max_product_errors, errors)
            if a < b:
                disagreements = sum(left != right for left, right in zip(shifts[a], shifts[b]))
                min_separation = min(min_separation, disagreements)
    assert max_product_errors == 0
    assert min_separation == degree

    print(f'Ball radius {radius}, epsilon 1/{epsilon_denominator}')
    print(f'Degrees 1 through {cutoff}: {checked} generator permutations checked, all force distance 0 between images of 0 and {radius}')
    print(f'Degree {degree}: maximum local multiplication error {max_product_errors}/{degree}, minimum pairwise distance {min_separation}/{degree}')


if __name__ == '__main__':
    main()
