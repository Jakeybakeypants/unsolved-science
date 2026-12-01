from itertools import product
from math import factorial


def main():
    checked = 0
    injective = 0
    finite_countermodels = 0
    for size in range(1, 7):
        count = 0
        for images in product(range(size), repeat=size):
            image = set(images)
            is_injective = len(image) == len(images)
            is_surjective = image == set(range(size))
            count += is_injective
            finite_countermodels += is_injective and not is_surjective
            checked += 1
        assert count == factorial(size)
        injective += count
    assert (checked, injective, finite_countermodels) == (50069, 873, 0)
    print(f'Finite models: {checked} checked, {injective} injective maps, {finite_countermodels} countermodels.')
    print('The finite result holds at every size: injectivity gives an image of size n inside a codomain of size n.')

    # Exact algebra for the entire natural-number domain, not a sample of it.
    a, b = 1, 1
    assert a > 0 and b >= 0  # a*x + b is a natural number for every natural x.
    assert a != 0  # Equal outputs imply a*(x-y) = 0, hence x = y.
    omitted = 0
    numerator = omitted - b
    assert numerator < 0  # With a > 0, no natural x solves a*x = numerator.
    print(f'Infinite countermodel: f(x) = {a}*x + {b} on N is injective; reaching {omitted} requires {a}*x = {numerator}.')
    print('Verdicts for the same sentence: valid over finite structures; invalid over unrestricted structures.')


if __name__ == '__main__':
    main()
