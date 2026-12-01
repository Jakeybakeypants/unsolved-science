from math import sqrt
from random import Random

PITCH = 128
OFFSET = 1.25
ANCHORS = ((0, 0), (PITCH, 0), (0, PITCH))
HEADINGS = ((1, 0), (0, 1), (-1, 0), (0, -1))


def move(point, heading, distance):
    return tuple(p + distance * h for p, h in zip(point, heading))


def squared_ranges(point):
    return tuple(sum((p - a) ** 2 for p, a in zip(point, anchor)) for anchor in ANCHORS)


def scene(center, heading, mount_sign):
    # The passive simulator sees two labeled body landmarks, not the antenna.
    front = move(center, heading, 2)
    rear = move(center, heading, -2)
    observation = (squared_ranges(front), squared_ranges(rear))
    antenna = move(center, heading, mount_sign * OFFSET)
    return observation, antenna


def recover_landmark(ranges):
    r0, rx, ry = ranges
    return ((r0 - rx + PITCH ** 2) / (2 * PITCH),
            (r0 - ry + PITCH ** 2) / (2 * PITCH))


def predict(observation, offset):
    front, rear = map(recover_landmark, observation)
    center = tuple((f + r) / 2 for f, r in zip(front, rear))
    heading = tuple((f - r) / 4 for f, r in zip(front, rear))
    return move(center, heading, offset)


def mse(predictions, targets):
    return sum(sum((p - t) ** 2 for p, t in zip(prediction, target))
               for prediction, target in zip(predictions, targets)) / len(targets)


def main():
    rng = Random(20219)
    poses = [((rng.randrange(-80, 81), rng.randrange(-80, 81)), rng.choice(HEADINGS))
             for _ in range(256)]
    front_obs, front_truth = zip(*(scene(c, h, 1) for c, h in poses))
    rear_obs, rear_truth = zip(*(scene(c, h, -1) for c, h in poses))
    assert front_obs == rear_obs
    separation = sqrt(mse(front_truth, rear_truth))
    assert separation == 2 * OFFSET
    baseline = [predict(obs, 0) for obs in front_obs]
    shortcut = [predict(obs, OFFSET) for obs in front_obs]
    front_base = mse(baseline, front_truth)
    front_error = mse(shortcut, front_truth)
    rear_error = mse(shortcut, rear_truth)
    paired_base = (front_base + mse(baseline, rear_truth)) / 2
    paired_shortcut = (front_error + rear_error) / 2
    # For any common prediction p, the mean paired squared error is
    # squared distance from p to the pair midpoint plus separation squared / 4.
    lower_bound = separation / 2
    assert front_error == 0 and rear_error == separation ** 2
    assert sqrt(paired_base) == lower_bound
    assert paired_shortcut > paired_base
    print(f'Identical observation pairs: {len(poses)}/{len(poses)}; true antenna separation: {separation:.2f} m')
    print(f'Front-only RMSE: body-center baseline {sqrt(front_base):.3f} m, fixed-front shortcut {sqrt(front_error):.3f} m')
    print(f'Rear-only RMSE for the same shortcut on the same inputs: {sqrt(rear_error):.3f} m')
    print(f'Balanced RMSE: baseline {sqrt(paired_base):.3f} m, shortcut {sqrt(paired_shortcut):.3f} m; optimal lower bound {lower_bound:.3f} m')


if __name__ == '__main__':
    main()
