from fractions import Fraction as F

# Planck units. The scalar is frozen during a unit flux discharge.
# Use the flat-space thin-wall action as a specified leading-order model.
m_planck = F(1)
charge = F(1, 10**8)
gap = F(1, 10**12)
flux = gap / charge + charge / 2
assert (flux**2 - (flux - charge)**2) / 2 == gap
cap = charge * m_planck
threshold = F(400)
false_energy = 3 * gap
true_energy = false_energy - gap
coefficients = []

for name, tension in [('cap saturation', cap), ('subcap membrane', cap / 10)]:
    assert 0 < tension <= cap
    radius = 3 * tension / gap
    # B(R) / pi^2 is wall area times tension minus the volume gain.
    derivative = 6 * tension * radius**2 - 2 * gap * radius**3
    assert radius > 0 and derivative == 0
    coefficient = 2 * tension * radius**3 - gap * radius**4 / 2
    assert coefficient == F(27, 2) * tension**4 / gap**3
    coefficients.append(coefficient)
    # The rational bounds 3 < pi < 22/7 imply 9 < pi^2 < 10.
    lower, upper = 9 * coefficient, 10 * coefficient
    false_hr2 = false_energy * radius**2 / (3 * m_planck**2)
    true_hr2 = true_energy * radius**2 / (3 * m_planck**2)
    assert 0 < true_hr2 < false_hr2 < F(1, 100)
    assert upper < threshold or lower > threshold
    side = 'above' if lower > threshold else 'below'
    print(f'{name}: T/cap={tension / cap}, B/pi^2={coefficient}, '
          f'{lower} < B < {upper}, {side} B*={threshold}, '
          f'false-vacuum (H R)^2={false_hr2}')

high, low = coefficients
assert 9 * high > threshold > 10 * low
assert high / low == 10**4
print(f'Same charge, flux gap and exact WGC pass; bounce exponent ratio={high / low}.')
