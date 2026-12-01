N = 1000
PAID = 400
EXCEPTION = N - PAID
MARGIN = 2
TRANSFER = 420


def world(switchers):
    # Rows contain the observed use, observed sales margin, and unobserved
    # sales margin under the specified no-exception baseline.
    rows = [('paid', MARGIN, MARGIN)] * PAID
    rows += [('exception', 0, MARGIN)] * switchers
    rows += [('exception', 0, 0)] * (EXCEPTION - switchers)
    observed = tuple((use, actual) for use, actual, baseline in rows)
    loss = sum(baseline - actual for use, actual, baseline in rows)
    return observed, loss


def main():
    low_ledger, low_loss = world(60)
    high_ledger, high_loss = world(360)
    assert low_ledger == high_ledger
    low_gap = TRANSFER - low_loss
    high_gap = TRANSFER - high_loss
    assert (low_loss, high_loss, low_gap, high_gap) == (120, 720, 300, -300)

    support = set()
    for switchers in range(EXCEPTION + 1):
        ledger, loss = world(switchers)
        assert ledger == low_ledger
        support.add(loss)
    assert support == set(range(0, 1201, MARGIN))
    print(f'Identical observed ledgers: {PAID} paid uses, {EXCEPTION} exception uses, '
          f'{PAID * MARGIN} sales margin, {TRANSFER} compensation transfer')
    print(f'World A: lost margin {low_loss}; transfer minus loss {low_gap:+d}')
    print(f'World B: lost margin {high_loss}; transfer minus loss {high_gap:+d}')
    print(f'Same ledger supports {len(support)} loss values from {min(support)} to {max(support)}')
    print(f'Any single ledger-based loss estimate has worst-case absolute error at least '
          f'{(max(support) - min(support)) // 2} under this model')


if __name__ == '__main__':
    main()
