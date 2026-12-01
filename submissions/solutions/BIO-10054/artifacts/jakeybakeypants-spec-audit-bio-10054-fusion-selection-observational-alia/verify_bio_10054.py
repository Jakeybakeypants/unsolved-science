from fractions import Fraction as F
from itertools import product


def fusion(x, y):
    return (((x + y) / 2, F(1)),)


def selection(x, y):
    return ((x, F(1, 2)), (y, F(1, 2)))


def report_law(states, reports):
    # The latent state is drawn once per trial. Reports are independent conditional on it.
    return {
        bits: sum(weight * p ** sum(bits) * (1 - p) ** (reports - sum(bits))
                  for p, weight in states)
        for bits in product((0, 1), repeat=reports)
    }


def agreement(law):
    return law[(0, 0)] + law[(1, 1)]


def main():
    grid = [F(i, 16) for i in range(17)]
    gaps = []
    disagreement_conditions = 0
    for x, y in product(grid, repeat=2):
        a, b = fusion(x, y), selection(x, y)
        single_a, single_b = report_law(a, 1), report_law(b, 1)
        gaps.extend(abs(single_a[k] - single_b[k]) for k in single_a)
        pair_gap = agreement(report_law(b, 2)) - agreement(report_law(a, 2))
        assert pair_gap == (x - y) ** 2 / 2
        disagreement_conditions += pair_gap > 0
    assert max(gaps) == 0
    assert disagreement_conditions == 272
    x, y = F(1, 4), F(3, 4)
    a, b = fusion(x, y), selection(x, y)
    assert agreement(report_law(a, 2)) == F(1, 2)
    assert agreement(report_law(b, 2)) == F(5, 8)
    print(f'Cue conditions: {len(grid) ** 2}; maximum single-report probability gap: {max(gaps)} (exact)')
    print('Fusion always uses the cue midpoint; selection always uses just one cue per trial.')
    print(f'At cues {x} and {y}, both predict P(report=1)={report_law(a, 1)[(1,)]}.')
    print(f'With two conditionally independent reports of the same state, agreement is {agreement(report_law(a, 2))} for fusion and {agreement(report_law(b, 2))} for selection.')
    print(f'The paired-report predictions differ on {disagreement_conditions} grid conditions.')


if __name__ == '__main__':
    main()
