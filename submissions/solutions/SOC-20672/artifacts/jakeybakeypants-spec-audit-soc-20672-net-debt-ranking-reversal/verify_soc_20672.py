from fractions import Fraction


def leverage(noncash_assets, cash, debt, equity):
    assert equity > 0
    assert min(noncash_assets, cash, debt) >= 0
    assert noncash_assets + cash == debt + equity
    return Fraction(debt - cash, equity), Fraction(debt, equity)


def main():
    firm_b_net, firm_b_gross = leverage(140, 20, 60, 100)
    for extra_borrowing in (0, 200):
        firm_a_net, firm_a_gross = leverage(
            120, 20 + extra_borrowing, 40 + extra_borrowing, 100
        )
        assert (firm_a_net, firm_b_net) == (Fraction(1, 5), Fraction(2, 5))
        assert firm_a_gross == Fraction(40 + extra_borrowing, 100)
        assert (firm_a_gross < firm_b_gross) == (extra_borrowing == 0)
        print(f'Extra borrowing retained as cash by A: {extra_borrowing}')
        print(f'Net debt / equity (A, B): {float(firm_a_net):.2f}, {float(firm_b_net):.2f}')
        print(f'Gross debt / equity (A, B): {float(firm_a_gross):.2f}, {float(firm_b_gross):.2f}')
    print('Both scenarios reconcile exactly. Identical net leverage evidence permits opposite gross leverage rankings.')


if __name__ == '__main__':
    main()
