from fractions import Fraction
from itertools import product
from math import log2

# Rows and columns share the same three symbols. Counts encode exact probabilities.
COUNTS = ((0, 2, 0), (2, 0, 0), (0, 0, 1))
TOTAL = sum(map(sum, COUNTS))
MAPS = tuple(mapping for mapping in product(range(2), repeat=3)
             if len(set(mapping)) == 2)


def exact_score(left, right):
    joint = [[0, 0], [0, 0]]
    for i, row in enumerate(COUNTS):
        for j, count in enumerate(row):
            joint[left[i]][right[j]] += count
    row_totals = list(map(sum, joint))
    col_totals = list(map(sum, zip(*joint)))
    # This rational equals 2 raised to TOTAL times mutual information in bits.
    score = Fraction(1)
    for a, row in enumerate(joint):
        for b, count in enumerate(row):
            if count:
                score *= Fraction(TOTAL * count, row_totals[a] * col_totals[b]) ** count
    return score


shared = max(exact_score(mapping, mapping) for mapping in MAPS)
separate = max(exact_score(left, right) for left, right in product(MAPS, repeat=2))
shared_witness = ((0, 0, 1), (0, 0, 1))
separate_witness = ((1, 0, 0), (0, 1, 0))
assert shared == exact_score(*shared_witness) == Fraction(3125, 256)
assert separate == exact_score(*separate_witness) == Fraction(3125, 108)
assert separate / shared == Fraction(64, 27)
assert separate_witness[0] != separate_witness[1]
print(f'Shared-map optimum over {len(MAPS)} assignments: exact score {shared}, {log2(shared) / TOTAL:.9f} bits')
print(f'Separate-map optimum over {len(MAPS) ** 2} pairs: exact score {separate}, {log2(separate) / TOTAL:.9f} bits')
print(f'Exact score ratio: {separate / shared}')
print(f'Mutual information gap: {log2(separate / shared) / TOTAL:.9f} bits')
