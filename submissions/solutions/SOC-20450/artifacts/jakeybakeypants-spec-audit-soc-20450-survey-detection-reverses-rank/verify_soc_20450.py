from fractions import Fraction as F
from math import comb


def recorded_rates(world):
    # Each pair is (true presence prevalence, detection given presence).
    # There are no false positives, and surveyed units are independent.
    return tuple(prevalence * detection for prevalence, detection in world)


def count_distribution(n, p):
    return tuple(comb(n, k) * p**k * (1 - p)**(n - k) for k in range(n + 1))


def contrast(world):
    return world[0][0] - world[1][0]


n = 100
world_a = ((F(3, 5), F(1, 3)), (F(1, 5), F(1, 2)))
world_b = ((F(1, 4), F(4, 5)), (F(4, 5), F(1, 8)))
rates_a = recorded_rates(world_a)
rates_b = recorded_rates(world_b)
assert rates_a == rates_b == (F(1, 5), F(1, 10))

# Compare the exact count law in each independent region.
# The rates also determine the law of the full labeled binary records.
for region, (p_a, p_b) in enumerate(zip(rates_a, rates_b), 1):
    law_a = count_distribution(n, p_a)
    law_b = count_distribution(n, p_b)
    assert sum(law_a) == sum(law_b) == 1
    tv = sum(abs(a - b) for a, b in zip(law_a, law_b)) / 2
    assert tv == 0
    print(f'Region {region}: detected rate = {p_a}; exact total variation = {tv}')

contrast_a = contrast(world_a)
contrast_b = contrast(world_b)
assert contrast_a == F(2, 5) and contrast_b == -F(11, 20)
print(f'True region 1 minus region 2 prevalence: {float(contrast_a):+.2f} versus {float(contrast_b):+.2f}')

# With unknown detection in (0, 1], any prevalence in [p, 1] is
# attainable by setting detection to p divided by prevalence.
lower = rates_a[0] - 1
upper = 1 - rates_a[1]
assert (lower, upper) == (F(-4, 5), F(9, 10))
minimax_error = abs(contrast_a - contrast_b) / 2
assert minimax_error == F(19, 40)
print(f'Sharp contrast bounds even with known detected rates: [{float(lower):+.2f}, {float(upper):+.2f}]')
print(f'Any record-only contrast estimator has worst-world expected absolute error >= {float(minimax_error):.3f} across these two worlds')
