from fractions import Fraction


def main():
    # Fixed synthetic records for defensive alert adjudication.
    # Both systems see the same records in each stratum.
    sizes = (900, 100)
    correct = {'A': (810, 10), 'B': (720, 40)}
    pooled = {name: Fraction(sum(hits), sum(sizes)) for name, hits in correct.items()}
    rates = {name: tuple(Fraction(h, n) for h, n in zip(hits, sizes)) for name, hits in correct.items()}
    balanced = {name: sum(values) / len(sizes) for name, values in rates.items()}
    pooled_gap = pooled['A'] - pooled['B']
    balanced_gap = balanced['A'] - balanced['B']
    delta_first, delta_second = (a - b for a, b in zip(rates['A'], rates['B']))
    tie_weight = -delta_second / (delta_first - delta_second)
    assert pooled_gap == Fraction(3, 50)
    assert balanced_gap == -Fraction(1, 10)
    assert tie_weight == Fraction(3, 4)
    print(f'Fixed shared stratum sizes: {sizes}; correct counts: {correct}')
    print(f'Exact pooled accuracy: A={pooled["A"]}, B={pooled["B"]}; A minus B={pooled_gap}')
    print(f'Exact equal-stratum accuracy: A={balanced["A"]}, B={balanced["B"]}; A minus B={balanced_gap}')
    print(f'Exact tie at first-stratum weight {tie_weight}; A wins above it and B wins below it.')
    print('The winner reverses with no change to records, predictions, or arithmetic precision.')


if __name__ == '__main__':
    main()
