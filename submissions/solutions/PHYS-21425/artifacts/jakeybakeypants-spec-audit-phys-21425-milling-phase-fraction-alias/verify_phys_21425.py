from math import exp, isclose


def peak(x, center, width):
    return exp(-0.5 * ((x - center) / width) ** 2)


angles = [10.0 + i / 50 for i in range(1501)]
crystal = [900 * peak(x, 15, 0.12) + 650 * peak(x, 22, 0.16) + 400 * peak(x, 31, 0.20) for x in angles]
halo = [120 * peak(x, 24, 3.6) for x in angles]


def pattern(fraction, scale, background):
    crystalline_weight = scale * (1 - fraction)
    diffuse_weight = scale * fraction + background
    return [30 + crystalline_weight * c + diffuse_weight * h for c, h in zip(crystal, halo)]


# Same unmilled reference in both accounts; no constraint links its scale to the milled run.
reference_a = pattern(0.0, 1.0, 0.25)
reference_b = pattern(0.0, 1.0, 0.25)
a = (0.25, 1.0, 1.25)
b = (0.625, 2.0, 0.25)
y_a = pattern(*a)
y_b = pattern(*b)
assert reference_a == reference_b
assert y_a == y_b
assert y_a != reference_a
assert all(y > 0 for y in y_a)
gap = abs(a[0] - b[0])

# A standard with known response and a nonoverlapping peak measures the run scale.
standard_a, standard_b = (200 * p[1] for p in (a, b))
for p, standard in zip((a, b), (standard_a, standard_b)):
    recovered_fraction = 1 - 0.75 / (standard / 200)
    assert isclose(recovered_fraction, p[0], abs_tol=1e-12)

print(f'Angle bins per trace: {len(angles)}')
print(f'Maximum difference between milled traces: {max(abs(x - y) for x, y in zip(y_a, y_b)):.1f} expected counts')
print(f'Maximum pre-to-post change in either account: {max(abs(x - y) for x, y in zip(reference_a, y_a)):.2f} expected counts')
print(f'Amorphous fractions: {a[0]:.1%} vs {b[0]:.1%}; gap: {100 * gap:.1f} percentage points')
print(f'Any single estimate from the common traces has worst-case absolute error of at least {50 * gap:.2f} percentage points')
print('Identical expected counts also give identical count distributions under independent Poisson noise.')
print(f'Calibrated standard distinguishes the two scales: {standard_a:.0f} vs {standard_b:.0f} expected counts')
