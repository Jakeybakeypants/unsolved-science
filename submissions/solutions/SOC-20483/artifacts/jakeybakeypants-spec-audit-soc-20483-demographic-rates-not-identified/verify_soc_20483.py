from fractions import Fraction


def vital_rates(year):
    early = 2 * min(year, 10)
    late = 2 * max(year - 20, 0)
    return (30 - late, 30 - early), (30 + early - 2 * late, 30 - late)


def population_path(rates):
    path = [Fraction(1_000_000)]
    for births, deaths in rates:
        assert 0 <= births <= 1000 and 0 <= deaths <= 1000
        path.append(path[-1] * Fraction(1000 + births - deaths, 1000))
    return path


def first_mortality_decline(rates):
    return next(year for year, (_, deaths) in enumerate(rates) if deaths < rates[0][1])


def main():
    a, b = map(list, zip(*(vital_rates(year) for year in range(31))))
    path_a, path_b = population_path(a), population_path(b)
    max_population_gap = max(abs(x - y) for x, y in zip(path_a, path_b))
    max_death_rate_gap = max(abs(da - db) for (_, da), (_, db) in zip(a, b))
    timing_a, timing_b = first_mortality_decline(a), first_mortality_decline(b)
    assert max_population_gap == 0
    assert a[0] == b[0] == (30, 30)
    assert a[-1] == b[-1] == (10, 10)
    assert a[15] == (30, 10) and b[15] == (50, 30)
    assert max_death_rate_gap == 20 and (timing_a, timing_b) == (1, 21)
    print(f'Max population discrepancy across {len(path_a)} annual totals: {max_population_gap} people (exact)')
    print(f'Shared initial and terminal birth/death rates: {a[0]} and {a[-1]} per 1000')
    print(f'Year 15 birth/death rates per 1000: history A {a[15]}, history B {b[15]}')
    print(f'First mortality decline: year {timing_a} versus year {timing_b}')
    print(f'Max death-rate gap: {max_death_rate_gap} per 1000; any common estimate has error at least {max_death_rate_gap // 2} per 1000 in one history')


if __name__ == '__main__':
    main()
