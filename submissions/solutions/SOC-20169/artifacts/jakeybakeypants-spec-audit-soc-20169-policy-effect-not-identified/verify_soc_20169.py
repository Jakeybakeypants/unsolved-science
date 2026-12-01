from collections import Counter
from fractions import Fraction
from itertools import product


def observed_distribution(rows):
    counts = Counter((adoption, treated if adoption else untreated)
                     for adoption, untreated, treated in rows)
    return {cell: Fraction(count, len(rows)) for cell, count in counts.items()}


def average_effect(rows):
    return Fraction(sum(treated - untreated for _, untreated, treated in rows),
                    len(rows))


def main():
    causal = [(adoption, int(draw == 0), int(draw < 3))
              for adoption, draw in product(range(2), range(4))]
    confounded = [(int(draw < (3 if readiness else 1)), readiness, readiness)
                  for readiness, draw in product(range(2), range(4))]
    observed = observed_distribution(causal)
    assert observed == observed_distribution(confounded)
    treated_risk = observed[1, 1] / (observed[1, 0] + observed[1, 1])
    untreated_risk = observed[0, 1] / (observed[0, 0] + observed[0, 1])
    assert treated_risk - untreated_risk == Fraction(1, 2)
    assert average_effect(causal) == Fraction(1, 2)
    assert average_effect(confounded) == 0
    for (adoption, success), probability in sorted(observed.items()):
        print(f'Both worlds: P(adoption={adoption}, success={success}) = {probability}')
    print(f'Observed success rates in both worlds: adopters={treated_risk}, non-adopters={untreated_risk}')
    print(f'Intervention risk differences: causal={average_effect(causal)}, confounded={average_effect(confounded)}')


if __name__ == '__main__':
    main()
