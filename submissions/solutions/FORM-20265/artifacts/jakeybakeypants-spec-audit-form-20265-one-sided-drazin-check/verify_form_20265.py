from itertools import product


def multiply(a, b):
    return tuple(
        tuple(sum(a[i][k] * b[k][j] for k in range(2)) for j in range(2))
        for i in range(2)
    )


def diagonal(a, b):
    return ((a, 0), (0, b))


def check_order(a, b):
    # For idempotent A, X = A is a valid GD inverse.
    # The index-one GD inverse equations force AX = XA = A.
    # Multiplying XB = A on the left by A forces AB = A.
    # Multiplying BX = A on the right by A forces BA = A.
    # Conversely, if both equalities hold, X = A witnesses the order.
    assert multiply(a, a) == a
    left = multiply(a, b) == a
    right = multiply(b, a) == a
    return left, left and right


def main():
    fixtures = [diagonal(a, b) for a, b in product((0, 1), repeat=2)]
    fixture_results = [check_order(a, b) for a, b in product(fixtures, repeat=2)]
    agreements = sum(left == full for left, full in fixture_results)
    positives = sum(full for _, full in fixture_results)
    assert (agreements, positives) == (16, 9)
    print(f'Diagonal fixtures: {agreements}/16 agreements, including {positives} positives')

    a = diagonal(1, 0)
    shears = [((1, 0), (c, 0)) for c in range(-50, 51) if c != 0]
    assert all(multiply(b, b) == b for b in shears)
    shear_results = [check_order(a, b) for b in shears]
    false_positives = sum(left and not full for left, full in shear_results)
    assert false_positives == len(shears) == 100
    print(f'Noncommuting idempotents: {false_positives}/100 false positives')
    b = ((1, 0), (1, 0))
    print(f'Example: A = {a}, AB = {multiply(a, b)}, BA = {multiply(b, a)}')


if __name__ == '__main__':
    main()
