from fractions import Fraction


def measure(demand, domestic, imports):
    assert len(demand) == len(domestic) == len(imports)
    assert all(d > 0 and x >= 0 and m >= 0 and x + m <= d
               for d, x, m in zip(demand, domestic, imports))
    served = sum(domestic) + sum(imports)
    return {
        'domestic': sum(domestic),
        'imports': sum(imports),
        'unmet': tuple(d - x - m for d, x, m in zip(demand, domestic, imports)),
        'domestic_share': Fraction(sum(domestic), served),
        'coverage': Fraction(served, sum(demand)),
    }


def main():
    # Two non-interchangeable product classes, fixed demand, one period.
    demand = (60, 40)
    baseline = measure(demand, (24, 16), (36, 24))
    withdrawal = measure(demand, (18, 12), (0, 0))
    replacement = measure(demand, (60, 40), (0, 0))

    for label, result in [('baseline', baseline), ('withdrawal', withdrawal),
                          ('replacement', replacement)]:
        import_cut = baseline['imports'] - result['imports']
        domestic_gain = result['domestic'] - baseline['domestic']
        unmet_gain = sum(result['unmet']) - sum(baseline['unmet'])
        assert import_cut == domestic_gain + unmet_gain
        print(f"{label}: domestic share={result['domestic_share']:.0%}, "
              f"coverage={result['coverage']:.0%}, domestic deliveries={result['domestic']}, "
              f"imports={result['imports']}, unmet by class={result['unmet']}")
        print(f'  import cut={import_cut} = domestic delivery gain {domestic_gain} '
              f'+ unmet demand increase {unmet_gain}')

    assert withdrawal['domestic_share'] == replacement['domestic_share'] == 1
    assert withdrawal['domestic_share'] > baseline['domestic_share']
    assert withdrawal['imports'] == replacement['imports'] == 0 < baseline['imports']
    assert withdrawal['domestic'] < baseline['domestic']
    assert withdrawal['coverage'] == Fraction(3, 10)
    assert replacement['coverage'] == baseline['coverage'] == 1
    print('Both candidates beat baseline on both import metrics and tie at the optimum.')
    print('Only replacement preserves service and increases domestic deliveries.')


if __name__ == '__main__':
    main()
