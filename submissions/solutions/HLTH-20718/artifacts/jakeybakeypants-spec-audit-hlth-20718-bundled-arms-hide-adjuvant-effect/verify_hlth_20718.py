from fractions import Fraction

N = 1000
# Keys are (preoperative backbone, postoperative policy).
# Values count patients event-free at two years per 1000 under each regime.
worlds = {
    'benefit': {(0, 0): 500, (0, 1): 750, (1, 0): 450, (1, 1): 700},
    'harm': {(0, 0): 500, (0, 1): 300, (1, 0): 850, (1, 1): 700},
}
observed_arms = ((0, 0), (1, 1))

def observed_rows(world):
    return tuple((a, b, int(rank < world[a, b]))
                 for a, b in observed_arms for rank in range(N))

def brier(rows, predictions):
    return sum((predictions[a, b] - y) ** 2 for a, b, y in rows) / len(rows)

rows = observed_rows(worlds['benefit'])
assert rows == observed_rows(worlds['harm'])
# Prespecified toy forecasts, scored on the observed bundle assignments only.
pooled = {arm: Fraction(3, 5) for arm in observed_arms}
by_arm = {(0, 0): Fraction(1, 2), (1, 1): Fraction(7, 10)}
baseline = brier(rows, pooled)
benchmark = brier(rows, by_arm)
assert baseline - benchmark == Fraction(1, 100)
effects = {name: Fraction(world[0, 1] - world[0, 0], N)
           for name, world in worlds.items()}
assert effects['benefit'] == Fraction(1, 4)
assert effects['harm'] == -Fraction(1, 5)
print(f'Identical observed rows across worlds: {len(rows)}; arm rates: 0.50 and 0.70')
print(f'Observed-arm Brier: pooled baseline={float(baseline):.3f}, arm forecast={float(benchmark):.3f}')
for name, effect in effects.items():
    print(f'{name}: effect of adding the postoperative policy at backbone 0 = {100 * float(effect):+.0f} percentage points')
print('The same benchmark improvement is compatible with opposite clinical recommendations.')
