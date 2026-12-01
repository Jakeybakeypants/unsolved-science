from fractions import Fraction as F


def safe_path(t):
    return t, F(0)


def colliding_path(t, left, right):
    u = (t - left) / (right - left)
    height = 64 * u**3 * (1 - u)**3 if 0 < u < 1 else F(0)
    return t, height


def squared_clearance_margin(point, center, radius):
    return sum((coordinate - origin)**2 for coordinate, origin in zip(point, center)) - radius**2


def main():
    sample_times = [F(i, 8) for i in range(9)]
    left, right = sample_times[:2]
    witness_time = (left + right) / 2
    center = (witness_time, F(1))
    radius = F(1, 4)
    safe_samples = [safe_path(t) for t in sample_times]
    colliding_samples = [colliding_path(t, left, right) for t in sample_times]
    assert safe_samples == colliding_samples
    assert safe_samples[0] == (F(0), F(0))
    assert safe_samples[-1] == (F(1), F(0))
    sampled_margin = min(squared_clearance_margin(point, center, radius) for point in colliding_samples)
    safe_global_margin = squared_clearance_margin(safe_path(witness_time), center, radius)
    collision_margin = squared_clearance_margin(colliding_path(witness_time, left, right), center, radius)
    # On the safe path the margin is (t - witness_time)**2 + safe_global_margin.
    assert sampled_margin == F(241, 256)
    assert safe_global_margin == F(15, 16)
    assert collision_margin == -F(1, 16)
    print(f'Identical exact waypoint positions: {len(sample_times)}/{len(sample_times)}')
    print(f'Minimum sampled squared clearance margin for both paths: {sampled_margin}')
    print(f'Global minimum squared clearance margin for safe path: {safe_global_margin}')
    print(f'Squared clearance margin for colliding path at t={witness_time}: {collision_margin}')


if __name__ == '__main__':
    main()
