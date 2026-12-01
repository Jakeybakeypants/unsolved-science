from random import Random

CASE_COUNT = 1024
PUBLIC_SEED = 20401
HELD_OUT_RUNS = 64


def cases(seed):
    rng = Random(seed)
    intended_answers = [0, 1] * (CASE_COUNT // 2)
    rng.shuffle(intended_answers)
    for index, answer in enumerate(intended_answers):
        noisy_cue = answer if index % 4 else 1 - answer
        yield noisy_cue, answer


def accuracy(predictions, answers):
    return sum(prediction == answer for prediction, answer in zip(predictions, answers, strict=True)) / len(answers)


def main():
    public_cues, public_answers = zip(*cases(PUBLIC_SEED))
    replay = tuple(public_answers)
    public_baseline = accuracy(public_cues, public_answers)
    public_replay = accuracy(replay, public_answers)
    held_out_scores = []
    for seed in range(PUBLIC_SEED + 1, PUBLIC_SEED + 1 + HELD_OUT_RUNS):
        cues, answers = zip(*cases(seed))
        assert accuracy(cues, answers) == public_baseline
        held_out_scores.append(accuracy(replay, answers))
    held_out_mean = sum(held_out_scores) / len(held_out_scores)
    assert public_replay == 1.0 and public_baseline == 0.75
    assert abs(held_out_mean - 0.5) < 0.02
    print(f'Public fixed suite: replay {public_replay:.2%}, cue baseline {public_baseline:.2%}')
    print(f'Public margin: {100 * (public_replay - public_baseline):+.2f} percentage points')
    print(f'{HELD_OUT_RUNS} fresh seeds: replay {held_out_mean:.2%}, cue baseline {public_baseline:.2%}')
    print(f'Held-out margin: {100 * (held_out_mean - public_baseline):+.2f} percentage points')
    print('Replay predictions use only case position. Expected fresh-seed accuracy is exactly 50% because each position has a balanced answer marginal.')


if __name__ == '__main__':
    main()
