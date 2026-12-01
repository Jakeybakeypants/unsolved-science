from fractions import Fraction as F


def measure(rates):
    # Two one-hectare fields with identical crop response but different leaching risk.
    vulnerable, ordinary = rates
    assert all(0 <= n <= 125 for n in rates)
    harvest = sum(F(8 * n, n + 50) for n in rates)
    fertilizer = sum(rates)
    leached = F(4 * vulnerable**2 + ordinary**2, 1000)
    return harvest, fertilizer, leached


baseline = measure((5, 115))
low_loss = measure((20, 90))
high_loss = measure((90, 20))

assert low_loss[:2] == high_loss[:2]
for result in (low_loss, high_loss):
    assert result[0] > baseline[0] and result[1] < baseline[1]
assert low_loss[2] < baseline[2] < high_loss[2]
assert high_loss[2] > 2 * baseline[2]

for name, (harvest, fertilizer, leached) in (
    ('Baseline', baseline), ('Low-loss reform', low_loss), ('High-loss reform', high_loss)
):
    print(f'{name}: harvest={float(harvest):.6f} t, fertilizer={fertilizer} kg N, leached={float(leached):.3f} kg N')
print('Exact tie on both scored totals; both reforms strictly beat the baseline on both totals.')
print(f'High-loss reform leaches {float(high_loss[2] / baseline[2]):.3f} times the baseline nitrogen load.')
