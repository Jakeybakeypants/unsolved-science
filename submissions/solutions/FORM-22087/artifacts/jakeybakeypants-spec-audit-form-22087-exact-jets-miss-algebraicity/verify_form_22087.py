from fractions import Fraction
from math import factorial


def main():
    for order in (8, 32, 128):
        witness = tuple(Fraction(1, factorial(k)) for k in range(order + 1))
        target = [Fraction(1)]
        for k in range(1, order + 3):
            target.append(target[-1] / k)

        # Compare derivatives of a polynomial graph and the exponential graph.
        checked = tuple(
            witness[k] * factorial(k) == target[k] * factorial(k)
            for k in range(order + 1)
        )
        assert all(checked)
        first_unchecked = order + 1
        witness_derivative = Fraction(0)
        target_derivative = target[first_unchecked] * factorial(first_unchecked)
        assert target_derivative - witness_derivative == 1
        print(f'Order {order}: {sum(checked)}/{len(checked)} exact derivative checks pass')
        print(f'  Derivative {first_unchecked}: polynomial={witness_derivative}, exponential={target_derivative}')

    print('The polynomial graph is algebraic, while the exponential graph is not.')
    print('If a nonzero polynomial P(x,y) vanished on the exponential graph,')
    print('divide P(x,exp(x)) by exp(d*x), where d is its degree in y.')
    print('As real x tends to positive infinity, all lower terms tend to zero.')
    print('The nonzero leading polynomial in x cannot tend to zero.')
    print('This demonstrates a limitation of a finite exact test, with no claim about deployed verifier behavior.')


if __name__ == '__main__':
    main()
