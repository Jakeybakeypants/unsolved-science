def make_arm(documented_reuse, undocumented_reuse):
    return [(True, 1)] * documented_reuse + [(True, 0)] * (900 - documented_reuse) + [(False, 1)] * undocumented_reuse + [(False, 0)] * (100 - undocumented_reuse)


def observed(arm):
    return tuple(outcome if documented else None for documented, outcome in arm)


def full_reuse(arm):
    return sum(outcome for _, outcome in arm)


benefit = (make_arm(45, 50), make_arm(9, 10))
harm = (make_arm(45, 0), make_arm(9, 100))
records = tuple(map(observed, benefit))
assert records == tuple(map(observed, harm))
control, intervention = records
c, i = control.count(1), intervention.count(1)
missing_c, missing_i = control.count(None), intervention.count(None)
assert len(control) == len(intervention) == 1000
assert missing_c == missing_i == 100
print(f'Documented: control {c}/900 = {c / 9:.1f}%, intervention {i}/900 = {i / 9:.1f}%')
print(f'Apparent relative reduction: {100 * (c - i) / c:.1f}%')
print('Both worlds have identical observed records, including missing-status indicators.')
for name, (control_arm, intervention_arm) in [('Benefit', benefit), ('Harm', harm)]:
    a, b = full_reuse(control_arm), full_reuse(intervention_arm)
    print(f'{name}: full reuse control={a}/1000, intervention={b}/1000, difference={(b - a) / 10:+.1f} percentage points')
assert full_reuse(benefit[1]) < full_reuse(benefit[0])
assert full_reuse(harm[1]) > full_reuse(harm[0])
low = i - c - missing_c
high = i + missing_i - c
assert (low, high) == (-136, 64)
print(f'Sharp bounds on the full intervention-minus-control difference: [{low / 10:+.1f}, {high / 10:+.1f}] percentage points')
