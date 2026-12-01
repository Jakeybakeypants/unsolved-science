from fractions import Fraction as F


def main():
    years = 5
    discount = F(1, 20)
    incremental_tax = F(20)

    def score(principal, coupon_rate):
        annual_coupon = principal * coupon_rate
        debt_pv = sum(
            (annual_coupon + (principal if year == years else 0))
            / (1 + discount) ** year
            for year in range(1, years + 1)
        )
        return principal, debt_pv, incremental_tax + principal - debt_pv

    baseline = score(F(100), F(1, 20))
    candidate = score(F(150), F(3, 20))
    print('Deterministic counterexample using an illustrative baseline, not the pending verifier')
    print('Both designs regularize the same accounts, collect 20 in incremental tax today, and repay principal in year 5.')
    print('All amounts are in common monetary units; annual discount rate is 5%.')
    for label, result in [('Baseline (5% coupon)', baseline), ('Candidate (15% coupon)', candidate)]:
        gross, debt_pv, fiscal_npv = result
        print(f'{label}: gross subscriptions={float(gross):.2f}, debt-service PV={float(debt_pv):.2f}, net fiscal PV={float(fiscal_npv):.2f}')
    gross_gain = candidate[0] / baseline[0] - 1
    fiscal_change = candidate[2] - baseline[2]
    assert baseline[1] == 100 and baseline[2] == 20
    assert gross_gain == F(1, 2) and candidate[2] < 0 < baseline[2]
    print(f'Gross-subscription rule: candidate wins by {float(gross_gain):.0%}.')
    print(f'Net-fiscal-PV rule: candidate loses by {float(-fiscal_change):.2f} and turns a fiscal gain into a loss.')


if __name__ == '__main__':
    main()
