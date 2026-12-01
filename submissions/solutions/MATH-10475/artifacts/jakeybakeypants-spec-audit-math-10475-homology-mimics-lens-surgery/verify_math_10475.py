from collections import deque


def compose(left, right):
    return tuple(left[i] for i in right)


def power(permutation, exponent):
    result = tuple(range(len(permutation)))
    for _ in range(exponent):
        result = compose(result, permutation)
    return result


def generated_group(generators):
    identity = tuple(range(len(generators[0])))
    seen = {identity}
    queue = deque([identity])
    while queue:
        current = queue.popleft()
        for generator in generators:
            product = compose(current, generator)
            if product not in seen:
                seen.add(product)
                queue.append(product)
    return seen


def main():
    # Trefoil group: x^2 = y^3, meridian m = x y^-1.
    # The preferred longitude is x^2 m^-6, so +2 filling sets x^2 = m^4.
    # Abelianizing gives the relations 2x - 3y = 0 and -2x + 4y = 0.
    (a, b), (c, d) = ((2, -3), (-2, 4))
    trefoil_h1_order = abs(a * d - b * c)
    unknot_h1_order = 2
    assert trefoil_h1_order == unknot_h1_order == 2

    identity = (0, 1, 2, 3)
    x = (1, 0, 2, 3)
    y = (0, 2, 3, 1)
    meridian = compose(x, power(y, 2))
    assert power(x, 2) == power(y, 3) == identity
    assert power(meridian, 4) == power(x, 2)
    assert compose(x, y) != compose(y, x)
    quotient_order = len(generated_group((x, y)))
    assert quotient_order == 24

    print(f'Unknot +2 filling: L(2,1), H1 = Z/{unknot_h1_order}, fundamental group Z/2.')
    print(f'Trefoil +2 filling: H1 = Z/{trefoil_h1_order}, fundamental group surjects onto S4 of order {quotient_order}.')
    print('Integral homology agrees in all degrees by Poincare duality. The nonabelian quotient rules out every lens space for the trefoil filling.')


if __name__ == '__main__':
    main()
