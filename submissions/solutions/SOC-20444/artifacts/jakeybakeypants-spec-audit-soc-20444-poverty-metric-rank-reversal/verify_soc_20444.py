from fractions import Fraction


def poverty_metrics(incomes, line):
    gaps = [Fraction(max(line - income, 0), line) for income in incomes]
    n = len(gaps)
    return (Fraction(sum(gap > 0 for gap in gaps), n),
            sum(gaps) / n,
            sum(gap ** 2 for gap in gaps) / n)


def main():
    line = 100
    baseline = (20, 90, 90, 110)
    transfers = {'A': (10, 10, 10, 0), 'B': (30, 0, 0, 0)}
    assert all(sum(t) == 30 and min(t) >= 0 for t in transfers.values())
    scores = {'baseline': poverty_metrics(baseline, line)}
    for label, transfer in transfers.items():
        after = tuple(x + dx for x, dx in zip(baseline, transfer))
        assert sum(after) == sum(baseline) + 30
        scores[label] = poverty_metrics(after, line)
    h0, g0, s0 = scores['baseline']
    ha, ga, sa = scores['A']
    hb, gb, sb = scores['B']
    assert ha < hb == h0
    assert ga == gb < g0
    assert sb < sa < s0
    print('Poverty line: 100; both ledgers spend 30; no income falls.')
    print('Ledger     Headcount    Mean gap    Squared gap')
    for label, (h, g, s) in scores.items():
        print(f'{label:8s}   {float(h):9.4f}   {float(g):9.4f}   {float(s):11.4f}')
    print('Lower is better: headcount selects A; squared gap selects B; mean gap ties.')
    print(f'A removes {h0 - ha} of the population from the poverty count; B removes none.')
    print(f'B reduces squared-gap severity by {s0 - sb}; A reduces it by {s0 - sa}.')


if __name__ == '__main__':
    main()
