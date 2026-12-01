from fractions import Fraction


def share_change(before, after):
    return Fraction(after[0], after[1]) - Fraction(before[0], before[1])


def main():
    # Synthetic panel with equally sized pre- and post-adoption windows.
    # Document pairs count references to Grand Challenges and total documents.
    documents = ((10, 100), (60, 100))
    # Funding pairs give independently classified priority budgets and total budgets.
    funding = {
        'funding expansion': ((20, 100), (45, 100)),
        'funding contraction': ((20, 100), (10, 100)),
    }
    text_change = share_change(*documents)
    threshold = Fraction(1, 20)
    text_decisions = []
    funding_decisions = []
    for world, budgets in funding.items():
        funding_change = share_change(*budgets)
        text_decisions.append(text_change >= threshold)
        funding_decisions.append(funding_change >= threshold)
        print(f'{world}: documents {float(100 * text_change):+.0f} pp, '
              f'funding {float(100 * funding_change):+.0f} pp')
    assert text_decisions == [True, True]
    assert funding_decisions == [True, False]
    gap = share_change(*funding['funding expansion']) - share_change(*funding['funding contraction'])
    assert gap == Fraction(35, 100)
    print('Illustrative +5 pp threshold: document screen passes both worlds.')
    print('Funding screen passes expansion and fails contraction.')
    print(f'Identical document inputs conceal a {float(100 * gap):.0f} pp difference in funding change.')


if __name__ == '__main__':
    main()
