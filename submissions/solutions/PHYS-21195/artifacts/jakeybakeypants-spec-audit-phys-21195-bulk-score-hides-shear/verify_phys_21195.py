from math import hypot, isclose


def energy(model, dilation=0.0, shear=0.0):
    axial, diagonal = model
    bonds = ((1, 0, axial), (0, 1, axial), (1, 1, diagonal), (-1, 1, diagonal))
    scale = 1.0 + dilation
    return sum(0.5 * k * (hypot(scale * x + shear * y, scale * y) - hypot(x, y)) ** 2
               for x, y, k in bonds)


def moduli(model):
    h = 0.0001
    zero = energy(model)
    bulk = (energy(model, dilation=h) + energy(model, dilation=-h) - 2 * zero) / (4 * h * h)
    shear = (energy(model, shear=h) + energy(model, shear=-h) - 2 * zero) / (h * h)
    axial, diagonal = model
    assert isclose(bulk, (axial + 2 * diagonal) / 2, rel_tol=0.00001)
    assert isclose(shear, diagonal, rel_tol=0.00001)
    return bulk, shear


reference = (1.0, 1.0)
baseline = (1.0, 0.75)
candidate = (2.98, 0.01)
truth = moduli(reference)


def relative_errors(model):
    return tuple(abs(value / target - 1) for value, target in zip(moduli(model), truth))


base_error = relative_errors(baseline)
cand_error = relative_errors(candidate)
curve_gap = max(abs(energy(reference, dilation=i / 1000) - energy(candidate, dilation=i / 1000))
                for i in range(-100, 101))
assert curve_gap < 0.000000000001
assert cand_error[0] < 0.000000001 < base_error[0]
assert cand_error[1] > 0.98 and base_error[1] < 0.26
print(f'Maximum hydrostatic energy gap across 201 strain points: {curve_gap:.3e}')
print(f'Baseline relative errors: bulk {base_error[0]:.2%}, shear {base_error[1]:.2%}')
print(f'Candidate relative errors: bulk {cand_error[0]:.2%}, shear {cand_error[1]:.2%}')
print(f'Candidate shear compliance is {truth[1] / moduli(candidate)[1]:.2f} times reference')
print('Ranking reverses: candidate wins on bulk, baseline wins on shear.')
