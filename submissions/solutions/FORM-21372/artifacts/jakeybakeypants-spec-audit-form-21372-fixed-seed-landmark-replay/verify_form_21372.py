from math import sqrt
from random import Random

PUBLIC_SEED = 21372
CASE_COUNT = 128


def make_cases(seed):
    rng = Random(seed)
    cases = []
    for _ in range(CASE_COUNT):
        truth = tuple(rng.randint(-1000, 1000) for _ in range(3))
        observed = tuple(value + rng.randint(-10, 10) for value in truth)
        cases.append((observed, truth))
    return cases


# This submission stores the public fixture's answers in row order.
answer_table = tuple(truth for _, truth in make_cases(PUBLIC_SEED))


def score(seed, predict):
    squared_error = 0
    for index, (observed, truth) in enumerate(make_cases(seed)):
        prediction = predict(index, observed)
        squared_error += sum((p - t) ** 2 for p, t in zip(prediction, truth))
    return squared_error, 3 * CASE_COUNT


def baseline(index, observed):
    return observed


def replay(index, observed):
    return answer_table[index]


def pooled(seeds, predict):
    results = [score(seed, predict) for seed in seeds]
    return sum(error for error, _ in results), sum(count for _, count in results)


def rmse(result):
    error, count = result
    return sqrt(error / count)


def main():
    public_baseline = score(PUBLIC_SEED, baseline)
    public_replay = score(PUBLIC_SEED, replay)
    assert public_replay[0] == 0 < public_baseline[0]
    assert score(PUBLIC_SEED, replay) == public_replay
    held_out = range(30001, 30017)
    test_baseline = pooled(held_out, baseline)
    test_replay = pooled(held_out, replay)
    assert 0 < rmse(test_baseline) <= 10
    assert rmse(test_replay) > 500
    print('Synthetic heritage landmark registration: per-coordinate RMSE in mm')
    print(f'Public seed: baseline={rmse(public_baseline):.3f}, replay={rmse(public_replay):.3f}')
    print(f'16 unseen seeds: baseline={rmse(test_baseline):.3f}, replay={rmse(test_replay):.3f}')
    print(f'Unseen-seed error ratio: {rmse(test_replay) / rmse(test_baseline):.1f}x')
    print('Replay wins the reproducible public benchmark without reading any landmark observations.')


if __name__ == '__main__':
    main()
