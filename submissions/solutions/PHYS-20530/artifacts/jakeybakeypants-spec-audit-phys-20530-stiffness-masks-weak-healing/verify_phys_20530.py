from math import isclose

# Same coupon geometry and bulk response in both cases.
# A bilinear cohesive interface represents the repaired crack plane.
BULK_K = 2000.0  # N/mm
INTERFACE_K = 1000.0  # N/mm


def coupon_curve(peak_force):
    peak_opening = peak_force / INTERFACE_K
    final_opening = 4.0 * peak_opening
    peak_displacement = peak_opening + peak_force / BULK_K
    assert peak_displacement < final_opening  # No snap-back in this test.
    return ((0.0, 0.0), (peak_displacement, peak_force), (final_opening, 0.0))


def force_at(curve, displacement):
    for (x0, f0), (x1, f1) in zip(curve, curve[1:]):
        if x0 <= displacement <= x1:
            return f0 + (f1 - f0) * (displacement - x0) / (x1 - x0)
    return 0.0


def work_to_separation(curve):
    return sum((x1 - x0) * (f0 + f1) / 2 for (x0, f0), (x1, f1) in zip(curve, curve[1:]))


virgin = coupon_curve(100.0)
strong_repair = coupon_curve(100.0)
weak_repair = coupon_curve(1.0)
# The damaged reference is a fully open, traction-free crack in tension.
probe_max = 0.00075  # mm, below the peak displacement of either repair
probes = [probe_max * i / 30 for i in range(31)]
virgin_stiffness = force_at(virgin, probe_max) / probe_max
damaged_stiffness = 0.0

for label, curve in [('full repair', strong_repair), ('weak repair', weak_repair)]:
    max_difference = max(abs(force_at(curve, x) - force_at(virgin, x)) for x in probes)
    stiffness = force_at(curve, probe_max) / probe_max
    stiffness_recovery = (stiffness - damaged_stiffness) / (virgin_stiffness - damaged_stiffness)
    peak_recovery = max(f for _, f in curve) / max(f for _, f in virgin)
    work_recovery = work_to_separation(curve) / work_to_separation(virgin)
    assert max_difference < 1e-12
    assert isclose(stiffness_recovery, 1.0)
    if label == 'weak repair':
        assert isclose(peak_recovery, 0.01)
        assert isclose(work_recovery, 0.0001)
    print(f'{label}: max low-load trace difference = {max_difference:.3g} N; stiffness recovery = {stiffness_recovery:.2%}; peak-load recovery = {peak_recovery:.2%}; separation-work recovery = {work_recovery:.4%}')
