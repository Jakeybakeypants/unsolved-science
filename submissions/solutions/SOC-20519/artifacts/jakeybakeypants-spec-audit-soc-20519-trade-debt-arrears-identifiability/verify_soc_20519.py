AMOUNT = 100
TERM_DAYS = 30
ISSUE_DAYS = (0, 90)
SNAPSHOT = 100


def observe(payment_days):
    assert all(paid >= issued for issued, paid in zip(ISSUE_DAYS, payment_days))
    outstanding = 0
    daily = []
    for day in range(181):
        billed = AMOUNT * ISSUE_DAYS.count(day)
        paid = AMOUNT * payment_days.count(day)
        outstanding += billed - paid
        assert outstanding >= 0
        daily.append((billed, paid, outstanding))
    delays = tuple(paid - issued for issued, paid in zip(ISSUE_DAYS, payment_days))
    arrears = AMOUNT * sum(
        issued + TERM_DAYS < SNAPSHOT < paid
        for issued, paid in zip(ISSUE_DAYS, payment_days)
    )
    late_share = 100 * sum(delay > TERM_DAYS for delay in delays) // len(delays)
    return daily, sum(delays) // len(delays), arrears, late_share


oldest_first = observe((90, 180))
newest_first = observe((180, 90))
assert oldest_first[0] == newest_first[0]
assert oldest_first[1] == newest_first[1] == 90
assert oldest_first[0][SNAPSHOT][2] == 100
assert oldest_first[2:] == (0, 100)
assert newest_first[2:] == (100, 50)
print('181 identical daily observations of billed euros, payments and outstanding balance')
print('Mean payment delay in both ledgers: 90 days')
print('Day 100 outstanding balance in both ledgers: EUR 100')
print('Day 100 overdue balance: EUR 0 versus EUR 100')
print('Share of invoices paid late: 100% versus 50%')