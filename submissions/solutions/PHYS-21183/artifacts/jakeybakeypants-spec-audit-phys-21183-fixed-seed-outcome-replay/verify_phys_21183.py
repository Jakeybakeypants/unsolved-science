import random

N = 20000


def outcomes(initial, seed):
    rng = random.Random(seed)
    return [state ^ (rng.random() < 0.25) for state in initial]


def brier(predictions, observed):
    return sum((p - y) ** 2 for p, y in zip(predictions, observed)) / len(observed)


def main():
    # Exactly one of two species occupies each site. A site switches species with probability 1/4.
    initial = [i % 2 for i in range(N)]
    public_outcomes = outcomes(initial, 21183)
    # Submission caches public targets by case position and ignores the forecast input.
    replay = list(public_outcomes)
    oracle = [0.75 if state else 0.25 for state in initial]
    fresh_outcomes = outcomes(initial, 78431)
    public_oracle = brier(oracle, public_outcomes)
    public_replay = brier(replay, public_outcomes)
    fresh_oracle = brier(oracle, fresh_outcomes)
    fresh_replay = brier(replay, fresh_outcomes)
    public_switch_rate = sum(x != y for x, y in zip(initial, public_outcomes)) / N
    expected_fresh_replay = 0.25 + 0.5 * public_switch_rate
    print(f'Public seed Brier: oracle={public_oracle:.6f}, replay={public_replay:.6f}')
    print(f'Fresh seed Brier:  oracle={fresh_oracle:.6f}, replay={fresh_replay:.6f}')
    print(f'Expected fresh Brier: oracle={3/16:.6f}, replay given cache={expected_fresh_replay:.6f}')
    print(f'Fresh replay/oracle loss ratio: {fresh_replay / fresh_oracle:.3f}')
    assert public_replay == 0 < public_oracle
    assert abs(fresh_oracle - 3/16) < 0.015
    assert abs(fresh_replay - expected_fresh_replay) < 0.02
    assert fresh_replay > 1.8 * fresh_oracle


if __name__ == '__main__':
    main()
