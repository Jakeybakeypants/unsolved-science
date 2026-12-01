def build_world(patterns):
    return [(reference ^ app_flip, reference, reference ^ target_flip, count * 100)
            for reference in (0, 1)
            for app_flip, target_flip, count in patterns]


def table(rows, first, second):
    result = [[0, 0], [0, 0]]
    for row in rows:
        result[row[first]][row[second]] += row[3]
    return result


def accuracy(counts):
    return (counts[0][0] + counts[1][1]) / sum(map(sum, counts))


def rates(counts):
    sensitivity = counts[1][1] / (counts[0][1] + counts[1][1])
    specificity = counts[0][0] / (counts[0][0] + counts[1][0])
    return sensitivity, specificity


def main():
    high = build_world([(0, 0, 89), (0, 1, 1), (1, 0, 1), (1, 1, 9)])
    low = build_world([(0, 0, 81), (0, 1, 9), (1, 0, 9), (1, 1, 1)])
    observed = table(high, 0, 1)
    assert observed == table(low, 0, 1) == [[9000, 1000], [1000, 9000]]
    assert table(high, 1, 2) == table(low, 1, 2) == observed
    agreement = accuracy(observed)
    n = sum(map(sum, observed))
    expected = sum(sum(observed[i]) * sum(row[i] for row in observed)
                   for i in (0, 1)) / n ** 2
    kappa = (agreement - expected) / (1 - expected)
    print(f'Both worlds: n={n}, app/reference table={observed}')
    print(f'Both worlds: agreement={agreement:.1%}, Cohen kappa={kappa:.3f}')
    print('Both worlds: reference sensitivity and specificity against target are 90%.')
    high_rates = rates(table(high, 0, 2))
    low_rates = rates(table(low, 0, 2))
    assert high_rates == (0.98, 0.98)
    assert low_rates == (0.82, 0.82)
    for label, (sensitivity, specificity) in [('A', high_rates), ('B', low_rates)]:
        print(f'World {label}: app target sensitivity={sensitivity:.1%}, specificity={specificity:.1%}')
    print(f'App target sensitivity differs by {100 * (high_rates[0] - low_rates[0]):.0f} percentage points.')
    print('The app outperforms the reference in world A and underperforms it in world B.')


if __name__ == '__main__':
    main()
