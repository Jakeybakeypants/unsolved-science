from math import cos, exp, pi, sin, sqrt

# Isothermal ideal ternary Maxwell-Stefan diffusion at unit total concentration.
# The periodic domain has length 2*pi, and the initial perturbation has wave number 1.
TRAIN = (1.0, 1.0, -2.0)
TEST = (1.0, -1.0, 0.0)
MEAN = (0.3, 0.3, 0.4)
TRUTH = (1.0, 1.0)
CANDIDATE = (0.01, 1.0)
BASELINE = (1.0, 0.5)
GRID = [2 * pi * i / 128 for i in range(128)]


def effective(mode, params):
    d12, d13 = params
    if mode == TRAIN:
        return d13
    return 1 / ((MEAN[0] + MEAN[1]) / d12 + MEAN[2] / d13)


def state(z, t, mode, params):
    d = effective(mode, params)
    amplitude = 0.08 * exp(-d * t)
    x = tuple(m + amplitude * v * cos(z) for m, v in zip(MEAN, mode))
    gradient = tuple(-amplitude * v * sin(z) for v in mode)
    flux = tuple(-d * g for g in gradient)
    return x, gradient, flux


def residual(mode, params):
    d12, d13 = params
    pair = ((0, d12, d13), (d12, 0, d13), (d13, d13, 0))
    worst = 0.0
    for t in (0.0, 0.25, 1.0):
        for z in GRID:
            x, gradient, flux = state(z, t, mode, params)
            assert min(x) > 0 and abs(sum(x) - 1) < 1e-14
            assert abs(sum(flux)) < 1e-14
            for i in range(3):
                rhs = sum((x[i] * flux[j] - x[j] * flux[i]) / pair[i][j]
                          for j in range(3) if i != j)
                worst = max(worst, abs(gradient[i] - rhs))
    return worst


def training_rmse(params):
    errors = []
    for t in (0.25, 0.5, 1.0):
        for z in GRID:
            predicted, _, _ = state(z, t, TRAIN, params)
            observed, _, _ = state(z, t, TRAIN, TRUTH)
            errors.extend((p - o) ** 2 for p, o in zip(predicted, observed))
    return sqrt(sum(errors) / len(errors))


worst = max(residual(mode, params) for mode in (TRAIN, TEST)
            for params in (TRUTH, CANDIDATE, BASELINE))
assert worst < 1e-13
assert all(state(z, t, TRAIN, CANDIDATE) == state(z, t, TRAIN, TRUTH)
           for t in (0.0, 0.25, 0.5, 1.0) for z in GRID)
base_error = training_rmse(BASELINE)
candidate_error = training_rmse(CANDIDATE)
true_amplitude = 0.08 * exp(-effective(TEST, TRUTH))
wrong_amplitude = 0.08 * exp(-effective(TEST, CANDIDATE))
relative_error = abs(wrong_amplitude / true_amplitude - 1)
assert candidate_error == 0 and base_error > 0.005 and relative_error > 1.6
print(f'Maximum Maxwell-Stefan constitutive residual: {worst:.3e}')
print(f'Symmetric-mode concentration RMSE: illustrative baseline={base_error:.6f}, candidate={candidate_error:.6f}')
print('Candidate also matches every sampled symmetric-mode flux exactly despite a 100-fold error in D12')
print(f'Antisymmetric-mode amplitude at t=1: truth={true_amplitude:.6f}, candidate={wrong_amplitude:.6f}; relative error={relative_error:.2%}')
