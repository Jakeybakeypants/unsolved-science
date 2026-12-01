from math import isclose

VOLUME = 10.0
OPEN_VOLUME = 0.1
DRY_MASS = 21.56
WATER_DENSITY = 1.0
GLASS_REFERENCE = 2.20
TARGET = 0.95


def specimen(matrix_density):
    solid = DRY_MASS / matrix_density
    closed = VOLUME - OPEN_VOLUME - solid
    assert closed >= 0.0
    external = solid + closed + OPEN_VOLUME
    saturated = DRY_MASS + WATER_DENSITY * OPEN_VOLUME
    suspended = saturated - WATER_DENSITY * external
    gas_displacement = solid + closed
    return (DRY_MASS, saturated, suspended, gas_displacement), solid / external, closed / external


glass, glass_true, glass_closed = specimen(GLASS_REFERENCE)
quartz, quartz_true, quartz_closed = specimen(2.65)
assert all(isclose(a, b, rel_tol=0.0, abs_tol=1e-12) for a, b in zip(glass, quartz))


def fixed_reference_score(readings):
    dry, saturated, suspended, _ = readings
    bulk_density = WATER_DENSITY * dry / (saturated - suspended)
    return bulk_density / GLASS_REFERENCE


glass_score = fixed_reference_score(glass)
quartz_score = fixed_reference_score(quartz)
assert isclose(glass_score, quartz_score, rel_tol=0.0, abs_tol=1e-12)
assert glass_score >= TARGET and quartz_score >= TARGET
assert glass_true >= TARGET > quartz_true
print('Matched measurements: dry mass, saturated mass, immersed apparent mass, gas displacement')
print('Glass matrix:', ', '.join(f'{x:.4f}' for x in glass))
print('Quartz matrix:', ', '.join(f'{x:.4f}' for x in quartz))
print(f'Fixed glass-reference scores: {glass_score:.2%}, {quartz_score:.2%}; both exceed the illustrative {TARGET:.0%} threshold')
print(f'True solid volume fractions: {glass_true:.2%}, {quartz_true:.2%}; only glass exceeds the threshold')
print(f'Closed pore fractions: {glass_closed:.2%}, {quartz_closed:.2%}')
print(f'True densification gap despite identical measurements: {100 * (glass_true - quartz_true):.2f} percentage points')
