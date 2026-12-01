from math import exp, fsum, log10

# Exact steady Darcy solutions for two equal-volume layers in a unit cube.
# Opposite x faces have fixed pressures; the other faces have no flow.
# The reference layers run along x; the candidate layers run across x.
# Each time is a separate steady flow probe of a prescribed porosity state.
# This is a witness for the written criterion, not the pending adapter.

def local_permeability(phi):
    return phi**3 / (1 - phi)**2


def probe(porosities, parallel):
    lo, hi = map(local_permeability, porosities)
    permeability = (lo + hi) / 2 if parallel else 2 / (1 / lo + 1 / hi)
    return fsum(porosities) / 2, permeability


def mae(prediction, reference):
    return fsum(abs(a[0] - b[0]) for a, b in zip(prediction, reference)) / len(reference)


def log_error(prediction, reference):
    return fsum(abs(log10(a[1] / b[1])) for a, b in zip(prediction, reference)) / len(reference)


times = range(11)
states = [(0.02 + 0.03 * exp(-t), 0.20 + 0.04 * exp(-t)) for t in times]
reference = [probe(state, True) for state in states]
candidate = [probe(state, False) for state in states]
baseline = [probe(tuple(phi + 0.0005 * t for phi in state), True) for t, state in zip(times, states)]
candidate_mae = mae(candidate, reference)
baseline_mae = mae(baseline, reference)
candidate_log = log_error(candidate, reference)
baseline_log = log_error(baseline, reference)
final_ratio = reference[-1][1] / candidate[-1][1]
assert candidate_mae == 0 < baseline_mae
assert baseline_log < 0.05 and candidate_log > 1.5
assert final_ratio > 375
print('Criterion witness using a constructed baseline, not an adapter run')
print(f'Bulk porosity MAE: candidate={candidate_mae:.6f}, baseline={baseline_mae:.6f}')
print(f'Permeability mean absolute log10 error: candidate={candidate_log:.6f}, baseline={baseline_log:.6f}')
print(f'Final reference/candidate permeability and leakage ratio: {final_ratio:.3f}x')
print('Porosity-only scoring strictly rewards the much worse leakage prediction.')
