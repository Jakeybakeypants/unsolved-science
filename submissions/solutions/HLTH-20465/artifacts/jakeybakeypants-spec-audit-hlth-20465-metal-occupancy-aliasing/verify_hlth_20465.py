from fractions import Fraction as F


def binding(k_mn, k_co, mn, co):
    w_mn, w_co = k_mn * mn, k_co * co
    z = 1 + w_mn + w_co
    return (w_mn + w_co) / z, w_mn / z, w_co / z


def mse(predicted, observed):
    return sum((p - y) ** 2 for p, y in zip(predicted, observed)) / len(observed)


# Synthetic one-site equilibrium with buffered free metal concentrations.
# Concentrations are in micromolar and association constants in inverse micromolar.
reference = (9, 1)
reversed_selectivity = (1, 9)
public_baseline = (9, 0)
mixtures = [(F(i, 10), F(i, 10)) for i in range(1, 101)]
observed = [binding(*reference, *row)[0] for row in mixtures]
scores = [mse([binding(*model, *row)[0] for row in mixtures], observed)
          for model in (reference, reversed_selectivity, public_baseline)]
assert scores[0] == scores[1] == 0 < scores[2]
print(f'Aggregate occupancy MSE on {len(mixtures)} mixtures: reference={scores[0]}, reversed={scores[1]}, toy baseline={float(scores[2]):.8g}')

total, mn_true, co_true = binding(*reference, F(1), F(1))
total_alt, mn_alt, co_alt = binding(*reversed_selectivity, F(1), F(1))
assert total == total_alt == F(10, 11)
assert mn_true > co_true and mn_alt < co_alt
assert mn_true - mn_alt == F(8, 11)
print(f'At 1 micromolar each: total occupancy={total}; Mn fraction among occupied sites is {mn_true / total} versus {mn_alt / total}')
print(f'Absolute Mn-bound occupancy error: {mn_true - mn_alt} ({100 * float(mn_true - mn_alt):.2f} percentage points)')

mixed_true = binding(*reference, F(1), F(2))[0]
mixed_alt = binding(*reversed_selectivity, F(1), F(2))[0]
assert mixed_alt - mixed_true == F(1, 30)
print(f'Changing the free Mn:Co ratio to 1:2 separates aggregate predictions: {mixed_true} versus {mixed_alt}, difference={mixed_alt - mixed_true}')
