from random import Random

N = 16384
PUBLIC_SEED = 20507
TEST_SEEDS = (1123, 3109, 7211, 9421)


def episodes(seed):
    rng = Random(seed)
    rows = []
    for episode_id in range(N):
        fault = rng.getrandbits(1)
        telemetry = fault ^ int(rng.random() < 0.25)
        rows.append((episode_id, telemetry, fault))
    return rows


def correct_counts(rows, predict):
    return sum(predict(episode_id, telemetry) == fault
               for episode_id, telemetry, fault in rows)


def baseline(episode_id, telemetry):
    return telemetry


public = episodes(PUBLIC_SEED)
memorized = {episode_id: fault for episode_id, _, fault in public}


def replay(episode_id, telemetry):
    return memorized[episode_id]


public_base = correct_counts(public, baseline) / N
public_replay = correct_counts(public, replay) / N
fresh = [episodes(seed) for seed in TEST_SEEDS]
total = N * len(fresh)
fresh_base = sum(correct_counts(rows, baseline) for rows in fresh) / total
fresh_replay = sum(correct_counts(rows, replay) for rows in fresh) / total

print('Illustrative verifier allowed by the text, not the pending adapter.')
print(f'Fixed public replay ({N} episodes): baseline={public_base:.4%}, lookup={public_replay:.4%}, lookup margin={100 * (public_replay - public_base):+.2f} pp')
print(f'Fresh seeds ({total} episodes): baseline={fresh_base:.4%}, lookup={fresh_replay:.4%}, lookup margin={100 * (fresh_replay - fresh_base):+.2f} pp')
print('Population accuracy: telemetry baseline=75%, frozen ID lookup=50%.')
assert public_replay == 1.0 and public_replay > public_base
assert abs(fresh_base - 0.75) < 0.02
assert abs(fresh_replay - 0.50) < 0.02
assert fresh_base - fresh_replay > 0.20
