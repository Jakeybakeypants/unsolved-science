def quadratic(matrix, x, y):
    a, b, c = matrix
    return a*x*x + 2*b*x*y + c*y*y


def audit(bound):
    k = bound + 1
    good = (1, 0, 1)
    bad = (2, -2*k, 2*k*k - 1)
    minima = [None, None]
    count = 0
    for x in range(-bound, bound + 1):
        for y in range(-bound, bound + 1):
            if x == 0 and y == 0:
                continue
            count += 1
            for i, matrix in enumerate((good, bad)):
                value = quadratic(matrix, x, y)
                assert value > 0
                if minima[i] is None or value < minima[i]:
                    minima[i] = value
    x, y = k, 1
    a, b, c = bad
    determinant = a*c - b*b
    good_value = quadratic(good, x, y)
    bad_value = quadratic(bad, x, y)
    assert count == (2*bound + 1)**2 - 1
    assert minima == [1, 1]
    assert bad_value == -1 and determinant == -2
    print(f'Exact box check, bound {bound}: both matrices pass all {count} tests; minima {minima}.')
    print(f'Omitted positive integer direction ({x}, {y}): identity gives {good_value}, candidate gives {bad_value}.')
    print(f'Candidate determinant = {determinant}; universal positivity fails exactly.')


if __name__ == '__main__':
    audit(100)
