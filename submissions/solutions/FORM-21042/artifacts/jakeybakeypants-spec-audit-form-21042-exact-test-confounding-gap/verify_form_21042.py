from collections import defaultdict
from fractions import Fraction as F
from math import comb


def observe(cases):
    law = defaultdict(F)
    ate = F(0)
    assert sum(weight for weight, _, _ in cases) == 1
    for weight, treated, potential in cases:
        observed = tuple(potential[i][int(i == treated)] for i in range(2))
        law[(treated, observed)] += weight
        ate += weight * F(sum(y1 - y0 for y0, y1 in potential), 2)
    return dict(law), ate


def tail(n, k, p):
    return sum(comb(n, j) * p**j * (1 - p)**(n - j) for j in range(k, n + 1))


# Each case has a probability, treated index, and two (Y(0), Y(1)) tuples.
# Under the sharp null, the high-outcome unit receives treatment 3/4 of the time.
null_cases = []
for high in range(2):
    potential = tuple((int(i == high), int(i == high)) for i in range(2))
    for treated in range(2):
        null_cases.append((F(3 if treated == high else 1, 8), treated, potential))
assert all(y0 == y1 for _, _, pair in null_cases for y0, y1 in pair)

# Under fair assignment, both units respond positively in 3/4 of pairs
# and negatively in 1/4 of pairs, independently of the treated index.
effect_cases = [(F(weight, 8), treated, (response, response))
                for weight, response in [(3, (0, 1)), (1, (1, 0))]
                for treated in range(2)]
null_law, null_ate = observe(null_cases)
effect_law, effect_ate = observe(effect_cases)
assert null_law == effect_law
assert (null_ate, effect_ate) == (0, F(1, 2))
p_win = sum(w for (t, y), w in null_law.items() if y[t] > y[1 - t])
assert p_win == F(3, 4)

n = 20
alpha = F(1, 20)
fair = F(1, 2)
cutoff = next(k for k in range(n + 1) if tail(n, k, fair) <= alpha)
reference_size = tail(n, cutoff, fair)
actual_size = tail(n, cutoff, p_win)
reported_p = tail(n, 18, fair)
assert cutoff == 15
assert reported_p == F(211, 1048576)
assert actual_size > 12 * alpha

print('Identical exact law for (treated index, outcomes by index):')
for outcome, weight in sorted(null_law.items()):
    print(f'  {outcome}: {weight}')
print(f'Average causal effects: sharp-null world = {null_ate}; randomized world = {effect_ate}')
print(f'Exact fair-assignment p-value for 18 treated wins in 20 pairs: {reported_p}')
print(f'Nominal 5% rule rejects at {cutoff} or more treated wins')
print(f'Rejection probability under fair-assignment reference: {reference_size} ({float(reference_size):.2%})')
print(f'Rejection probability under confounded sharp null: {actual_size} ({float(actual_size):.2%})')
