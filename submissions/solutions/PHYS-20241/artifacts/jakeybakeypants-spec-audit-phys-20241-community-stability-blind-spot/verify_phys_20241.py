from math import sqrt


def rhs(state, own, other):
    x, y = state
    return x * (2 - own * x - other * y), y * (2 - other * x - own * y)


def shift(state, slope, scale):
    return tuple(z + scale * v for z, v in zip(state, slope))


def trajectory(initial, own, other):
    state = initial
    samples = []
    h = 0.01
    for step in range(1, 601):
        k1 = rhs(state, own, other)
        k2 = rhs(shift(state, k1, h / 2), own, other)
        k3 = rhs(shift(state, k2, h / 2), own, other)
        k4 = rhs(shift(state, k3, h), own, other)
        state = tuple(z + h * (a + 2 * b + 2 * c + d) / 6 for z, a, b, c, d in zip(state, k1, k2, k3, k4))
        if step % 100 == 0:
            samples.append(state)
    return samples


def benchmark(own, other):
    return [value for z in (0.7, 1.0, 1.3) for state in trajectory((z, z), own, other) for value in state]


def rmse(prediction, reference):
    return sqrt(sum((p - r) ** 2 for p, r in zip(prediction, reference)) / len(reference))


truth = (1.5, 0.5)
baseline = (1.4, 0.5)
candidate = (0.5, 1.5)
reference = benchmark(*truth)
base_error = rmse(benchmark(*baseline), reference)
candidate_error = rmse(benchmark(*candidate), reference)
print(f'Symmetric benchmark, {len(reference)} species-by-time observations:')
print(f'  Baseline RMSE:  {base_error:.12g}')
print(f'  Candidate RMSE: {candidate_error:.12g}')
print(f'Transverse eigenvalue at coexistence: reference {truth[1] - truth[0]:+g}, candidate {candidate[1] - candidate[0]:+g}')

perturbed = (1.01, 0.99)
ref_end = trajectory(perturbed, *truth)[-1]
cand_end = trajectory(perturbed, *candidate)[-1]
ref_gap = abs(ref_end[0] - ref_end[1])
cand_gap = abs(cand_end[0] - cand_end[1])
print(f'After a species-contrast perturbation, absolute abundance gap at t=6: reference {ref_gap:.9g}, candidate {cand_gap:.9g}')
assert base_error > 0.01 and candidate_error < 1e-12
assert ref_gap < 0.0001 and cand_gap > 0.5
print('PROOF: The candidate beats the baseline on every tested trajectory type while reversing coexistence stability.')
