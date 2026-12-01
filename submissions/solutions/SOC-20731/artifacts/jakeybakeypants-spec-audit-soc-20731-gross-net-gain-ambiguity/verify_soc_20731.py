def gross_gain(receipts, documented_expenses):
    return receipts


def net_gain(receipts, documented_expenses):
    return receipts - documented_expenses


def exact_matches(rule, cases):
    return sum(rule(receipts, expenses) == expected
               for receipts, expenses, expected in cases)


def main():
    # Synthetic fixtures for an analytical screen permitted by the published criteria.
    # The expected amounts are fixture values, not court rulings.
    screening_cases = [(100 * index, 0, 100 * index) for index in range(1, 101)]
    disputed_cases = [(100 * index, 75 * index) for index in range(1, 101)]
    gross_score = exact_matches(gross_gain, screening_cases)
    net_score = exact_matches(net_gain, screening_cases)
    gross_amounts = [gross_gain(*case) for case in disputed_cases]
    net_amounts = [net_gain(*case) for case in disputed_cases]
    disagreements = sum(gross != net for gross, net in zip(gross_amounts, net_amounts))
    assert gross_score == net_score == len(screening_cases)
    assert disagreements == len(disputed_cases)
    assert sum(gross_amounts) == 505000
    assert sum(net_amounts) == 126250
    print(f'Exact screening matches: gross {gross_score}/100, net {net_score}/100')
    print(f'Cases with documented expenses: {disagreements}/100 outcomes differ')
    print(f'Amounts summed across synthetic cases: gross {sum(gross_amounts):,}, net {sum(net_amounts):,} monetary units')
    print(f'Difference across synthetic cases: {sum(gross_amounts) - sum(net_amounts):,} monetary units')


if __name__ == '__main__':
    main()
