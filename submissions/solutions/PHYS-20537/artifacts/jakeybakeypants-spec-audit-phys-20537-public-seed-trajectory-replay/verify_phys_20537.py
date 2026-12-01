from math import sin, sqrt, tau
from random import Random

FRAMES = 240
PUBLIC_SEED = 20537


def make_case(seed):
    rng = Random(seed)
    phases = [rng.uniform(0.0, tau) for _ in range(3)]
    offsets = [rng.uniform(-8.0, 8.0) for _ in range(3)]
    amplitudes = (4.0, 7.0, 12.0)
    truth = [
        tuple(offsets[k] + amplitudes[k] * sin(tau * i / (61 + 7 * k) + phases[k])
              for k in range(3))
        for i in range(FRAMES)
    ]
    observations = [tuple(x + rng.gauss(0.0, 0.5) for x in point) for point in truth]
    return observations, truth


def rmse(prediction, truth):
    assert len(prediction) == len(truth) == FRAMES
    return sqrt(sum((x - y) ** 2 for p, q in zip(prediction, truth)
                    for x, y in zip(p, q)) / FRAMES)


def score(observations, truth, replay_table):
    baseline = observations
    replay = [replay_table[i] for i, _ in enumerate(observations)]
    return rmse(baseline, truth), rmse(replay, truth)


public_observations, public_truth = make_case(PUBLIC_SEED)
# Build the submission's table before scoring, using the public simulation.
replay_table = tuple(public_truth)
public_baseline, public_replay = score(public_observations, public_truth, replay_table)
assert public_replay == 0.0 < public_baseline
print('Synthetic target tracking demonstration; not the MATCH dataset or verifier')
print(f'Public seed {PUBLIC_SEED}: baseline {public_baseline:.6f} mm, replay {public_replay:.6f} mm Euclidean RMSE')

# Keep the submission frozen and score independent trajectories.
held_out = []
for seed in range(20538, 20554):
    observations, truth = make_case(seed)
    held_out.append(score(observations, truth, replay_table))
mean_baseline = sum(b for b, _ in held_out) / len(held_out)
mean_replay = sum(r for _, r in held_out) / len(held_out)
worse = sum(r > b for b, r in held_out)
assert worse == len(held_out)
assert mean_replay > 5.0 * mean_baseline
print(f'Held-out mean case RMSE: baseline {mean_baseline:.6f} mm, replay {mean_replay:.6f} mm')
print(f'Replay loses on {worse}/{len(held_out)} unseen cases and has {mean_replay / mean_baseline:.2f} times the baseline error')
