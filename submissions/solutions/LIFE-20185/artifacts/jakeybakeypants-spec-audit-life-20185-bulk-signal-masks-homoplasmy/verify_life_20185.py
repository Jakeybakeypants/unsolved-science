from fractions import Fraction
from math import comb


def pooled_read_distribution(counts, copies_per_cell, depth):
    total = len(counts) * copies_per_cell
    marked = sum(counts)
    denominator = comb(total, depth)
    return [
        Fraction(comb(marked, k) * comb(total - marked, depth - k), denominator)
        for k in range(depth + 1)
    ]


copies = 100
uniform_mixture = [99] * 100
segregated_mixture = [100] * 99 + [0]
cutoff = Fraction(95, 100)

for name, counts in [('uniform mixture', uniform_mixture), ('segregated mixture', segregated_mixture)]:
    bulk = Fraction(sum(counts), len(counts) * copies)
    cell_level = Fraction(sum(k == copies for k in counts), len(counts))
    print(f'{name}: pooled marked fraction={bulk:.1%}; fully marked cells={cell_level:.1%}; pooled pass={bulk >= cutoff}; cell-level pass={cell_level >= cutoff}')
    assert bulk >= cutoff

assert sum(k == copies for k in uniform_mixture) == 0
assert Fraction(sum(k == copies for k in segregated_mixture), 100) >= cutoff
assert sum(uniform_mixture) == sum(segregated_mixture) == 9900
for depth in (100, 1000, 10000):
    a = pooled_read_distribution(uniform_mixture, copies, depth)
    b = pooled_read_distribution(segregated_mixture, copies, depth)
    assert sum(a) == sum(b) == 1
    tv = sum(abs(x - y) for x, y in zip(a, b)) / 2
    assert tv == 0
    print(f'Pooled sampling depth={depth}: exact total variation distance={tv}')
