from math import isclose, sqrt


def rate(k, K, p):
    return k * K * p / (1.0 + K * p)


def rates(world, p):
    return tuple(rate(k, K, p) for k, K in world)


def rmse(pred, truth):
    return sqrt(sum((a - b) ** 2 for a, b in zip(pred, truth)) / len(truth))


def winner(values):
    return max(range(len(values)), key=values.__getitem__)


public_p = 1.0
held_out_p = 100.0
world_a = ((1.0, 9.0), (5.0, 1.0 / 9.0))
public_truth = rates(world_a, public_p)
alt_K = (1.0 / 9.0, 9.0)
world_b = tuple((r * (1.0 + K * public_p) / (K * public_p), K) for r, K in zip(public_truth, alt_K))
assert all(isclose(a, b, rel_tol=1e-14) for a, b in zip(public_truth, rates(world_b, public_p)))

# Illustrative public benchmark, not the pending repository verifier.
baseline = (0.7, 0.7)
lookup = (0.9, 0.5)
baseline_error = rmse(baseline, public_truth)
lookup_error = rmse(lookup, public_truth)
assert lookup_error < 1e-14 < baseline_error

high_a = rates(world_a, held_out_p)
high_b = rates(world_b, held_out_p)
choice = winner(lookup)
assert choice == winner(high_b) != winner(high_a)
regret = 1.0 - high_a[choice] / max(high_a)
assert regret > 0.78

print(f'Public pressure {public_p:g}: both worlds give A={public_truth[0]:.6f}, B={public_truth[1]:.6f}')
print(f'Public RMSE: baseline={baseline_error:.6f}, lookup={lookup_error:.3g}')
print(f'Held-out pressure {held_out_p:g}, world 1: A={high_a[0]:.6f}, B={high_a[1]:.6f}; B wins')
print(f'Held-out pressure {held_out_p:g}, world 2: A={high_b[0]:.6f}, B={high_b[1]:.6f}; A wins')
print(f'Lookup selects A, losing {regret:.2%} of the attainable rate in world 1')
