from fractions import Fraction as Q


def fractional_integral(x, left, right):
    # Normalized Caputo–Fabrizio integral at order one half.
    # The input function is the derivative of a compactly supported primitive.
    if x <= left or x >= right:
        return Q(0)
    width = right - left
    u = (x - left) / width
    primitive = 64 * u**2 * (1 - u)**2
    derivative = 128 * u * (1 - u) * (1 - 2 * u) / width
    return (derivative + primitive) / 2


def main():
    grid = [Q(i, 8) for i in range(9)]
    left, right = grid[4], grid[5]
    witness = (left + right) / 2
    bound = Q(1)
    grid_values = [abs(fractional_integral(x, left, right)) for x in grid]
    witness_value = abs(fractional_integral(witness, left, right))
    violation = witness_value - bound
    assert grid_values == [Q(0)] * len(grid)
    assert max(grid_values) <= bound
    assert witness == Q(9, 16) and witness_value == Q(2)
    assert violation == Q(1)
    print(f'Passed {len(grid)} of {len(grid)} exact grid checks. Maximum checked value: {max(grid_values)}.')
    print(f'At x = {witness}, the exact value is {witness_value} and the bound is {bound}. Violation: {violation}.')


if __name__ == '__main__':
    main()
