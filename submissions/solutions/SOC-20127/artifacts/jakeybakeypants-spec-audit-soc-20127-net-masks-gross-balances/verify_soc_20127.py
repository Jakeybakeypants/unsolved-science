def gross_balances(fair_values):
    assets = sum(max(value, 0) for value in fair_values)
    liabilities = sum(max(-value, 0) for value in fair_values)
    return assets, liabilities


def net_only_balances(fair_values):
    net = sum(fair_values)
    return max(net, 0), max(-net, 0)


def main():
    # Each row gives two recognized derivatives at one reporting date.
    # The derivatives are with different counterparties and cannot be offset.
    cases = ((1, (110, -100)), (2, (105, -110)), (3, (120, -120)))
    net_errors = []
    gross_errors = []
    for date, fair_values in cases:
        assets, liabilities = gross_balances(fair_values)
        reported_assets, reported_liabilities = net_only_balances(fair_values)
        reference_net = assets - liabilities
        reported_net = reported_assets - reported_liabilities
        net_error = abs(reported_net - reference_net)
        gross_error = abs(reported_assets - assets) + abs(reported_liabilities - liabilities)
        net_errors.append(net_error)
        gross_errors.append(gross_error)
        print(f'Date {date}: net={reported_net}, net error={net_error}, '
              f'asset understatement={assets - reported_assets}, '
              f'liability understatement={liabilities - reported_liabilities}')

    assert net_errors == [0, 0, 0]
    assert gross_errors == [200, 210, 240]
    larger_book = (1_000_010, -1_000_000)
    assert net_only_balances(larger_book) == net_only_balances(cases[0][1])
    assert gross_balances(larger_book) == (1_000_010, 1_000_000)
    print(f'Maximum absolute net error: {max(net_errors)} monetary units')
    print(f'Maximum combined gross error: {max(gross_errors)} monetary units')
    print('A book with 1,000,000 in liabilities receives the same net-only result as date 1.')


if __name__ == '__main__':
    main()
