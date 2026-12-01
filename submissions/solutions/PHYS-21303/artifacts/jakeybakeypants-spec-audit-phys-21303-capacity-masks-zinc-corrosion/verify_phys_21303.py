from math import exp, sqrt


def simulate(corrosion_rate, isolation_rate, cycle):
    total_rate = corrosion_rate + isolation_rate
    active_zinc = exp(-total_rate * cycle)
    lost_zinc = 1.0 - active_zinc
    hydrogen = (corrosion_rate / total_rate) * lost_zinc
    isolated_zinc = (isolation_rate / total_rate) * lost_zinc
    assert abs(active_zinc + hydrogen + isolated_zinc - 1.0) < 1e-12
    return active_zinc, hydrogen


def capacity_rmse(prediction, reference):
    squared_errors = [(pred - obs) ** 2 for pred, obs in zip(prediction, reference)]
    return sqrt(sum(squared_errors) / len(squared_errors))


cycles = range(101)
corrosion_dominant = (0.0018, 0.0002)
isolation_dominant = (0.0002, 0.0018)
illustrative_baseline = (0.0016, 0.0002)
reference = [simulate(*corrosion_dominant, cycle)[0] for cycle in cycles]
candidate = [simulate(*isolation_dominant, cycle)[0] for cycle in cycles]
baseline = [simulate(*illustrative_baseline, cycle)[0] for cycle in cycles]

candidate_error = capacity_rmse(candidate, reference)
baseline_error = capacity_rmse(baseline, reference)
assert candidate_error == 0.0 < baseline_error
print(f'Capacity RMSE: candidate {candidate_error:.9f}, illustrative baseline {baseline_error:.9f}')

_, reference_hydrogen = simulate(*corrosion_dominant, 100)
_, candidate_hydrogen = simulate(*isolation_dominant, 100)
assert abs(reference_hydrogen / candidate_hydrogen - 9.0) < 1e-12
print(f'Cycle 100 H2 in mol per initial mol Zn: reference {reference_hydrogen:.6f}, candidate {candidate_hydrogen:.6f}, ratio {reference_hydrogen / candidate_hydrogen:.1f}')

reference_after = simulate(corrosion_dominant[0] / 2, corrosion_dominant[1], 100)[0]
candidate_after = simulate(isolation_dominant[0] / 2, isolation_dominant[1], 100)[0]
assert reference_after - candidate_after > 0.06
print(f'Cycle 100 retained capacity after halving corrosion: reference {reference_after:.2%}, candidate {candidate_after:.2%}')