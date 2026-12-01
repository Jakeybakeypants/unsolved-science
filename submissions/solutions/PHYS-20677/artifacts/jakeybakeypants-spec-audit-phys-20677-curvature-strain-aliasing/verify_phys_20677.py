from fractions import Fraction as F

# Local beam model: surface strain is axial strain plus offset times curvature.
H = F(1, 200)  # metres from the neutral axis
GAIN = F(2)  # fractional resistance change per unit strain

def reading(axial_strain, curvature, offset=H):
    return GAIN * (axial_strain + offset * curvature)

# Calibrate under pure bending; test at distinct curvatures under the same constraint.
calibration = [(k, reading(0, k)) for k in (0, 2, 4)]
slope = (calibration[-1][1] - calibration[0][1]) / 4
held_out = [F(1), F(3)]
errors = [abs(reading(0, k) / slope - k) for k in held_out]
assert max(errors) == 0
print(f'Pure-bending held-out maximum error: {float(max(errors)):g} 1/m')

# Same local gauge output: bending without extension versus extension without bending.
a = (F(0), F(4))
b = (F(1, 50), F(0))
signal = reading(*a)
assert signal == reading(*b) == F(1, 25)
separation = abs(a[1] - b[1])
minimax_error = separation / 2
midpoint = (a[1] + b[1]) / 2
assert max(abs(midpoint - state[1]) for state in (a, b)) == minimax_error
wrong_error = abs(signal / slope - b[1])
assert wrong_error == 4
print(f'Both states give {float(signal):.1%} resistance change; true curvatures: 4 and 0 1/m')
print(f'Pure-bending calibration error on axial extension: {float(wrong_error):g} 1/m')
print(f'Best possible worst-case error from one reading: {float(minimax_error):g} 1/m')

# An opposing gauge cancels common axial strain in this idealized model.
for state in (a, b):
    recovered = (reading(*state) - reading(*state, offset=-H)) / (2 * GAIN * H)
    assert recovered == state[1]
print('Opposing gauges recover both curvatures exactly in the model.')
