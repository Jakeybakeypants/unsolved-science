from collections import Counter
from math import sqrt

# Synthetic rigid domains, with coordinates in nanometers.
# The linker joins (0, 0, 0) to the mobile attachment at (0, 0, 4).
axial_anchors = ((0, 0, -2), (0, 0, -1), (0, 0, 0))
mobile_zero = ((2, 0, 4), (0, 1, 5), (-1, 1, 6))
mobile_half_turn = tuple((-x, -y, z) for x, y, z in mobile_zero)
poses = (mobile_zero, mobile_half_turn)
reference = (95, 5)
prediction = (5, 95)
off_axis_anchor = (3, 0, 0)


def squared_distance(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b))


def signature(pose):
    return tuple(squared_distance(a, b) for a in axial_anchors for b in pose)


def observable_counts(weights, measure):
    counts = Counter()
    for pose, weight in zip(poses, weights):
        counts[measure(pose)] += weight
    return counts


def tv(a, b):
    total_a, total_b = sum(a.values()), sum(b.values())
    return sum(abs(a[k] / total_a - b[k] / total_b) for k in a.keys() | b.keys()) / 2


axial_ref = observable_counts(reference, signature)
axial_pred = observable_counts(prediction, signature)
pose_tv = tv(Counter(dict(enumerate(reference))), Counter(dict(enumerate(prediction))))
holdout = lambda pose: squared_distance(off_axis_anchor, pose[0])
holdout_ref = observable_counts(reference, holdout)
holdout_pred = observable_counts(prediction, holdout)
mean_gap = abs(sum(sqrt(d) * w for d, w in holdout_ref.items()) / sum(reference) - sum(sqrt(d) * w for d, w in holdout_pred.items()) / sum(prediction))
assert axial_ref == axial_pred
assert abs(pose_tv - 0.9) < 1e-12
assert abs(tv(holdout_ref, holdout_pred) - 0.9) < 1e-12
assert mean_gap > 2
print(f'Joint distribution TV for all {len(signature(poses[0]))} axial distances: {tv(axial_ref, axial_pred):.3f}')
print(f'Relative pose distribution TV: {pose_tv:.3f}')
print(f'Held-out off-axis distance distribution TV: {tv(holdout_ref, holdout_pred):.3f}')
print(f'Held-out off-axis mean distance gap: {mean_gap:.3f} nm')
