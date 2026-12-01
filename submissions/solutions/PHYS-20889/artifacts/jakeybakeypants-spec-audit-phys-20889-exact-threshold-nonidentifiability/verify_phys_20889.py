from fractions import Fraction as Q

# Length is in cm, loss in inverse cm, and current density in kA/cm^2.
# Set both facet power reflectivities to exp(-1). The log mirror loss
# is then exactly 1 / length; no reflectivity approximation is needed.
J_TRANSPARENCY = Q(1)
J_CALIBRATION = Q(3)
L_CALIBRATION = Q(1, 20)
L_HOLDOUT = Q(1, 40)


def net_gain(current, length, slope, internal_loss):
    return slope * (current - J_TRANSPARENCY) - internal_loss - Q(1) / length


def threshold(length, slope, internal_loss):
    return J_TRANSPARENCY + (internal_loss + Q(1) / length) / slope


# An exact calibration threshold fixes only 2 * slope - internal_loss = 20.
predictions = set()
for slope in map(Q, range(10, 101)):
    internal_loss = 2 * slope - Q(1) / L_CALIBRATION
    assert slope > 0 and internal_loss >= 0
    assert net_gain(J_CALIBRATION, L_CALIBRATION, slope, internal_loss) == 0
    assert threshold(L_CALIBRATION, slope, internal_loss) == J_CALIBRATION
    predictions.add(threshold(L_HOLDOUT, slope, internal_loss))
assert len(predictions) == 91
print(f'Exact calibration: 91 admissible models give J = {J_CALIBRATION} at 500 um')
print(f'At 250 um: {len(predictions)} distinct thresholds, from {min(predictions)} to {max(predictions)} kA/cm^2')

a = threshold(L_HOLDOUT, Q(15), Q(10))
b = threshold(L_HOLDOUT, Q(30), Q(40))
assert (a, b, a - b) == (Q(13, 3), Q(11, 3), Q(2, 3))
print(f'Two positive-loss models predict {a} versus {b} kA/cm^2, a gap of {a - b}')