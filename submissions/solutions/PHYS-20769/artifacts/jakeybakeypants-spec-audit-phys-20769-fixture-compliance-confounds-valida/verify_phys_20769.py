from fractions import Fraction


def total_displacement(force, tissue_stiffness, fixture_stiffness):
    return force * (1 / tissue_stiffness + 1 / fixture_stiffness)


def rmse(predictions, observations):
    mse = sum((p - y) ** 2 for p, y in zip(predictions, observations, strict=True)) / len(observations)
    return float(mse) ** 0.5


models = [(Fraction(2), Fraction(18)), (Fraction(18), Fraction(2))]
threshold = 10
assert [kt > threshold for kt, kf in models] == [False, True]
screen_loads = [1, 2, 3, 4, 5]
lab_loads = [6, 9, 12, 15, 18]
# Synthetic stage-two readouts: model A generates the total travel plus readout error.
lab_readouts = [total_displacement(f, *models[0]) + Fraction(e, 100) for f, e in zip(lab_loads, [1, -1, 0, -1, 1], strict=True)]
for label, loads in [('Analytical screen', screen_loads), ('Synthetic held-out bench test', lab_loads)]:
    a, b = [[total_displacement(f, *model) for f in loads] for model in models]
    gap = max(abs(x - y) for x, y in zip(a, b, strict=True))
    assert gap == 0
    print(f'{label}: maximum prediction gap = {float(gap):.6f} mm')
    if label.startswith('Synthetic'):
        error_a, error_b = rmse(a, lab_readouts), rmse(b, lab_readouts)
        assert error_a == error_b
        print(f'Held-out RMSE: A = {error_a:.6f} mm; B = {error_b:.6f} mm')

# For the two compliance parameters, both design-matrix columns are the load vector.
s = sum(f * f for f in screen_loads + lab_loads)
determinant = s * s - s * s
assert s > 0 and determinant == 0
print(f'Normal matrix [[{s}, {s}], [{s}, {s}]]: rank 1 for 2 parameters')
print('Intrinsic tissue stiffness: A = 2 N/mm; B = 18 N/mm')
print('Opposite answers to tissue stiffness > 10 N/mm: A = no; B = yes')
local_a, local_b = [18 / kt for kt, kf in models]
assert local_a == 9 and local_b == 1
print(f'At 18 N, tissue-only displacement separates the models: A = {local_a} mm; B = {local_b} mm')
