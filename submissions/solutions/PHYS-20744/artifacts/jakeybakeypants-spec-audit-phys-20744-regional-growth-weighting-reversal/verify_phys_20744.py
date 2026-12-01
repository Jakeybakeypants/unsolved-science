from fractions import Fraction


def mean_economy_error(rows):
    return abs(sum(Fraction(end - start, start) for start, end in rows) / len(rows))


def regional_total_error(rows):
    start = sum(first for first, last in rows)
    end = sum(last for first, last in rows)
    return abs(Fraction(end - start, start))


def main():
    # One year of synthetic real GDP levels in common constant-price units.
    baseline = [(9000, 9090), (1000, 1010)]
    candidate = [(9000, 9900), (1000, 900)]
    split_candidate = [(1000, 1100)] * 9 + [(1000, 900)]

    assert mean_economy_error(candidate) == 0
    assert mean_economy_error(baseline) == regional_total_error(baseline) == Fraction(1, 100)
    assert regional_total_error(candidate) == Fraction(8, 100)
    assert mean_economy_error(candidate) < mean_economy_error(baseline)
    assert regional_total_error(candidate) > regional_total_error(baseline)
    assert regional_total_error(split_candidate) == regional_total_error(candidate)
    assert mean_economy_error(split_candidate) == Fraction(8, 100)

    print('Absolute error from zero growth, in percentage points:')
    print('trajectory                  mean economy rate    regional total rate')
    for name, rows in [('baseline', baseline), ('candidate', candidate), ('candidate, repartitioned', split_candidate)]:
        print(f'{name:25s} {float(100 * mean_economy_error(rows)):8.2f} {float(100 * regional_total_error(rows)):22.2f}')
    print('The candidate beats the baseline under the mean-rate score but is eight times worse under the regional-total score.')
    print('Repartitioning the same output changes the mean-rate score from 0 to 8 points without changing regional growth.')


if __name__ == '__main__':
    main()
