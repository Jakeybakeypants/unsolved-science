from fractions import Fraction
from math import comb


def claimed_term(n, a, b, horizon):
    return a * (b / a) ** n * (1 + comb(n, horizon + 2))


def recurrence_ratio(n, a, b, horizon):
    previous = claimed_term(n - 1, a, b, horizon)
    current = claimed_term(n, a, b, horizon)
    following = claimed_term(n + 1, a, b, horizon)
    return following * previous / current ** 2


def main():
    values = [Fraction(1, 2), Fraction(1), Fraction(2), Fraction(3)]
    for horizon in (8, 32, 64):
        checked = 0
        failed_next = 0
        for a in values:
            for b in values:
                assert claimed_term(0, a, b, horizon) == a
                assert claimed_term(1, a, b, horizon) == b
                for n in range(1, horizon + 1):
                    assert recurrence_ratio(n, a, b, horizon) == 1
                    checked += 1
                assert recurrence_ratio(horizon + 1, a, b, horizon) == 2
                failed_next += 1
        print(f'H={horizon}: {checked} exact recurrence checks passed; all {failed_next} initial pairs failed at n={horizon + 1}, with LHS/RHS=2 exactly')

    horizon = 64
    a, b = Fraction(1), Fraction(2)
    n = horizon + 1
    expected = claimed_term(n, a, b, horizon) ** 2 / claimed_term(n - 1, a, b, horizon)
    actual = claimed_term(n + 1, a, b, horizon)
    print(f'Witness x[{n + 1}]: recurrence requires {expected}; candidate gives {actual}')


if __name__ == '__main__':
    main()
