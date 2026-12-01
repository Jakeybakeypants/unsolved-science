from fractions import Fraction
from random import Random

FLOW = 1000  # Liters per second


def simulate(signals, a_multiplier):
    observations = []
    source_shares = []
    for x in signals:
        # Two upstream contributors share a recorded operating signal.
        # Their loads, in micrograms per second, mix before sampling.
        load_a = a_multiplier * x
        load_b = (100 - a_multiplier) * x
        total = load_a + load_b
        observations.append((x, FLOW, Fraction(total, FLOW)))
        source_shares.append(Fraction(load_a, total))
    return observations, source_shares


def mean(values):
    return sum(values, Fraction(0)) / len(values)


def score(observed, predicted, power):
    return mean([abs(a - b) ** power for a, b in zip(observed, predicted, strict=True)])


signals = list(range(1, 65))
Random(21222).shuffle(signals)
rows_a, shares_a = simulate(signals, 90)
rows_b, shares_b = simulate(signals, 10)
assert rows_a == rows_b
assert all(abs(a - b) == Fraction(4, 5) for a, b in zip(shares_a, shares_b, strict=True))

train = rows_a[:32]
test = rows_a[32:]
observed = [c for x, q, c in test]
baseline = [mean([c for x, q, c in train])] * len(test)
best_constant = [mean(observed)] * len(test)
# The submitted model hard-codes the first world's split.
predicted = [Fraction(90 * x + 10 * x, q) for x, q, c in test]
claimed_shares = [Fraction(9, 10)] * len(test)
baseline_mse = score(observed, baseline, 2)
constant_mse = score(observed, best_constant, 2)
model_mse = score(observed, predicted, 2)
error_a = score(shares_a[32:], claimed_shares, 1)
error_b = score(shares_b[32:], claimed_shares, 1)
midpoint = [Fraction(1, 2)] * len(test)
bound = Fraction(2, 5)
assert model_mse == 0 < constant_mse <= baseline_mse
assert error_a == 0 and error_b == Fraction(4, 5)
assert score(shares_a[32:], midpoint, 1) == score(shares_b[32:], midpoint, 1) == bound
print(f'Identical observable rows in both worlds: {len(rows_a)} of {len(rows_a)}')
print(f'Held-out concentration MSE in squared micrograms per squared liter: baseline={float(baseline_mse):.6f}, oracle constant={float(constant_mse):.6f}, submitted model={float(model_mse):.6f} in both worlds')
print(f'Source A share MAE: world 1={100 * float(error_a):.0f}, world 2={100 * float(error_b):.0f} percentage points')
print('Since true shares differ by 80 points on every row, the triangle inequality forces at least 40 points MAE in one world for any common prediction.')
print('Predicting 50 percent attains that worst-case lower bound.')
