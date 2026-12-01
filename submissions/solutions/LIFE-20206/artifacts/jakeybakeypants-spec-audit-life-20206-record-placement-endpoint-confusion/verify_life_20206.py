from fractions import Fraction
from math import comb


def count_distribution(n, positive_rate):
    return tuple(
        comb(n, k) * positive_rate ** k * (1 - positive_rate) ** (n - k)
        for k in range(n + 1)
    )


def total_variation(first, second):
    return sum(abs(a - b) for a, b in zip(first, second, strict=True)) / 2


# Synthetic example. A species-level character distinguishes the focal
# species from a distractor. Both placement hypotheses agree on that trait.
# A second character, anchored to genus references, differs by placement.
n = 40
focal_rate = Fraction(19, 20)
distractor_rate = Fraction(1, 20)
record_under_achatina = count_distribution(n, focal_rate)
record_under_alternative = count_distribution(n, focal_rate)
distractor = count_distribution(n, distractor_rate)

record_bayes_factor = record_under_achatina[n] / distractor[n]
placement_bayes_factor = record_under_achatina[n] / record_under_alternative[n]
record_tv = total_variation(record_under_achatina, record_under_alternative)

anchored_achatina = count_distribution(n, Fraction(9, 10))
anchored_alternative = count_distribution(n, Fraction(1, 10))
anchored_tv = total_variation(anchored_achatina, anchored_alternative)

assert record_bayes_factor == 19 ** n
assert placement_bayes_factor == 1 and record_tv == 0
assert anchored_tv > Fraction(99, 100)
print(f'Focal species versus distractor, all {n} scores positive: BF = {float(record_bayes_factor):.3e}')
print(f'Achatina versus alternative placement, same data: BF = {placement_bayes_factor}')
print(f'Placement separation over all possible record scores: TV = {record_tv}')
print(f'Best equal-prior placement accuracy using record scores: {float((1 + record_tv) / 2):.1%}')
print(f'Placement separation with a synthetic genus-anchored character: TV = {float(anchored_tv):.12f}')
