from itertools import product


def mixed_characteristic_truncation(coefficients, depth, ramification):
    # In Z_2[pi], pi**ramification = 2. Reduce modulo pi**depth.
    reduced = [0] * min(depth, ramification)
    for degree, coefficient in enumerate(coefficients):
        if degree < depth:
            quotient, remainder = divmod(degree, ramification)
            reduced[remainder] += coefficient * 2**quotient
    return tuple(
        coefficient % 2**((depth - 1 - degree) // ramification + 1)
        for degree, coefficient in enumerate(reduced)
    )


def equal_characteristic_truncation(coefficients, depth):
    return tuple((coefficients[i] if i < len(coefficients) else 0) % 2
                 for i in range(depth))


def main():
    ramification = 4
    total_pairs = 0
    for depth in range(1, ramification + 1):
        elements = list(product(range(2), repeat=depth))
        for left, right in product(elements, repeat=2):
            added = tuple(a + b for a, b in zip(left, right))
            multiplied = [0] * (2 * depth - 1)
            for i, a in enumerate(left):
                for j, b in enumerate(right):
                    multiplied[i + j] += a * b
            for coefficients in (added, multiplied):
                assert mixed_characteristic_truncation(
                    coefficients, depth, ramification
                ) == equal_characteristic_truncation(coefficients, depth)
        pairs = len(elements)**2
        total_pairs += pairs
        print(f'Depth {depth}: {pairs} ordered pairs, identical exact sum and product tables')

    depth = ramification + 1
    mixed_two = mixed_characteristic_truncation((2,), depth, ramification)
    equal_two = equal_characteristic_truncation((2,), depth)
    assert any(mixed_two) and not any(equal_two)
    print(f'Total: {total_pairs} ordered pairs, {2 * total_pairs} exact comparisons')
    print(f'Depth {depth}: 1 + 1 is {mixed_two} in the mixed characteristic quotient')
    print(f'Depth {depth}: 1 + 1 is {equal_two} in the equal characteristic quotient')
    print('The field sentence 1 + 1 = 0 is false over Q_2(pi) and true over F_2((t)).')


if __name__ == '__main__':
    main()
