from fractions import Fraction

# Each type has probability one half. Quantities are 0, 1, and 2.
VALUATIONS = ((0, 4, 4), (0, 4, 8))


def two_block(first_unit, second_unit):
    return (0, first_unit, first_unit + second_unit)


def two_part(fee, unit_price):
    return (0, fee + unit_price, fee + 2 * unit_price)


def expected_profit(tariff):
    payments = []
    for value in VALUATIONS:
        utilities = [v - payment for v, payment in zip(value, tariff)]
        quantity = max(range(len(utilities)), key=utilities.__getitem__)
        assert utilities.count(utilities[quantity]) == 1
        payments.append(tariff[quantity])
    return sum(payments) * Fraction(1, len(VALUATIONS))


def main():
    baseline = expected_profit(two_part(0, 2))
    candidate = expected_profit(two_block(3, 2))
    comparator = expected_profit(two_part(Fraction(1, 4), Fraction(7, 2)))
    assert baseline == 3 and candidate == 4 and comparator == Fraction(11, 2)
    assert baseline < candidate < comparator
    print(f'Expected profit of baseline two-part tariff: {baseline}')
    print(f'Expected profit of submitted two-block tariff: {candidate}')
    print(f'Expected profit of feasible two-part alternative: {comparator}')
    print(f'Baseline improvement: {candidate - baseline}')
    print(f'Two-part optimum lower bound: {comparator}')
    print(f'Shortfall against two-part optimum: at least {comparator - candidate}')


if __name__ == '__main__':
    main()
