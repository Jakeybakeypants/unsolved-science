from collections import Counter
from math import comb


def make_world(favorable):
    rows = []
    for arm in (0, 1):
        for i in range(100):
            observed = int(i < (60 if arm else 40))
            if arm == 0:
                y0, y1 = observed, int(favorable)
            else:
                y0, y1 = int(not favorable), observed
            rows.append((arm, y0, y1))
    return rows


def observed_table(rows):
    return Counter((arm, y1 if arm else y0) for arm, y0, y1 in rows)


def causal_effect_numerator(rows):
    return sum(y1 - y0 for _, y0, y1 in rows)


low = make_world(False)
high = make_world(True)
table = observed_table(low)
assert table == observed_table(high)
assert table == {(0, 0): 60, (0, 1): 40, (1, 0): 40, (1, 1): 60}
new_successes = table[1, 1]
total_successes = table[0, 1] + new_successes
observed_weight = comb(total_successes, new_successes) * comb(200 - total_successes, 100 - new_successes)
weights = [comb(total_successes, k) * comb(200 - total_successes, 100 - k) for k in range(101)]
p_value = sum(w for w in weights if w <= observed_weight) / comb(200, 100)
low_num, high_num = map(causal_effect_numerator, (low, high))
assert (low_num, high_num) == (-80, 120)
assert p_value < 0.01
print('Both worlds: 60/100 successes under new policy, 40/100 under incumbent')
print('Observed difference: +20 percentage points')
print(f'Two-sided Fisher p for observed association in either world: {p_value:.6f}')
print(f'World A causal effect: {100 * low_num / len(low):+.0f} percentage points')
print(f'World B causal effect: {100 * high_num / len(high):+.0f} percentage points')
print('Both causal bounds are attained: every unobserved binary outcome was set to minimize or maximize the effect.')
