from math import factorial, prod


def candidate(x, check_points):
    return prod(x - point for point in check_points)


def main():
    for count in (8, 32, 64):
        check_points = tuple(range(count))
        residuals = [candidate(x, check_points) for x in check_points]
        max_checked_residual = max(map(abs, residuals))
        witness = count
        witness_residual = candidate(witness, check_points)
        assert max_checked_residual == 0
        assert witness_residual == factorial(count) and witness_residual > 0
        print(f'{count} exact checks, maximum checked residual {max_checked_residual}')
        print(f'At x={witness}, exact residual {witness_residual}. The universal identity is false.')


if __name__ == '__main__':
    main()
