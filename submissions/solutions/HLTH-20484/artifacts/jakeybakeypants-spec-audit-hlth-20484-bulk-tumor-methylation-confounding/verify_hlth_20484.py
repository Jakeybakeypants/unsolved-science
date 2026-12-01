from fractions import Fraction
from math import comb


def count_law(q, n=100):
    return tuple(comb(n, k) * q**k * (1 - q)**(n - k) for k in range(n + 1))


def main():
    low, high = Fraction(1, 5), Fraction(4, 5)
    cutoff = Fraction(1, 2)
    pairs = [(Fraction(3, 5), Fraction(3, 20)),
             (Fraction(4, 5), Fraction(1, 5)),
             (Fraction(9, 10), Fraction(9, 40))]
    max_accuracy = Fraction(0)
    mae_floor = Fraction(0)
    for purity_low, purity_high in pairs:
        # Equal locus copy number, unmethylated background, no assay bias.
        q_low, q_high = purity_low * low, purity_high * high
        assert q_low == q_high and low < cutoff < high
        p_low, p_high = count_law(q_low), count_law(q_high)
        assert sum(p_low) == sum(p_high) == 1
        tv = sum(abs(a - b) for a, b in zip(p_low, p_high)) / 2
        assert tv == 0
        max_accuracy += sum(max(a, b) for a, b in zip(p_low, p_high)) / 2
        # Conditional on any observed count, both tumor fractions are equally likely.
        mae_floor += (high - low) / 2
        print(f'Bulk={float(q_low):.0%}; tumor={float(low):.0%} vs {float(high):.0%}; '
              f'purity={float(purity_low):.1%} vs {float(purity_high):.1%}; '
              f'count-law TV={float(tv):.0f}')
    max_accuracy /= len(pairs)
    mae_floor /= len(pairs)
    assert max_accuracy == Fraction(1, 2)
    assert mae_floor == Fraction(3, 10)
    print(f'Balanced paired benchmark: maximum tumor-status accuracy = {float(max_accuracy):.0%}')
    print(f'Minimum tumor-fraction MAE = {100 * float(mae_floor):.0f} percentage points')
    print('These bounds persist with exact bulk measurements because each pair has the same bulk fraction.')


if __name__ == '__main__':
    main()
