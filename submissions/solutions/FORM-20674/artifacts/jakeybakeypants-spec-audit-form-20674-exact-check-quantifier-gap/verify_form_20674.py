from fractions import Fraction
from math import factorial, prod


def squared_distance(a, b):
    return a * a + b * b


def submitted_formula(a, b, sampled_legs):
    # A rational polynomial that agrees on every sampled leg length.
    correction = Fraction(prod(a - s for s in sampled_legs), factorial(len(sampled_legs)))
    return squared_distance(a, b) * (1 + correction * correction)


def main():
    sampled_legs = tuple(range(1, 33))
    fixtures = [(a, b) for a in sampled_legs for b in range(1, 9)]
    exact_matches = sum(submitted_formula(a, b, sampled_legs) == squared_distance(a, b) for a, b in fixtures)
    assert exact_matches == len(fixtures) == 256

    a, b = 33, 1
    expected = squared_distance(a, b)
    reported = submitted_formula(a, b, sampled_legs)
    assert reported == 2 * expected
    error_percent = 100 * abs(reported - expected) / expected
    print(f'Exact fixture matches: {exact_matches}/{len(fixtures)}')
    print(f'Valid held-out right triangle: legs {a}, {b}; doubled area {a * b}')
    print(f'True squared hypotenuse: {expected}; submitted value: {reported}; relative error: {error_percent}%')
    print('All checks used exact arithmetic. This demonstrates the specification gap, not a run of the pending adapter.')


if __name__ == '__main__':
    main()
