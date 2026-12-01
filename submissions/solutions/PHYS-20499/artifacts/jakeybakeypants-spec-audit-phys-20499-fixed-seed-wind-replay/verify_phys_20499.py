from random import Random
from statistics import fmean

N = 4096
PUBLIC_SEED = 20499
FRESH_SEED = 20500


def available_power(speed):
    return 3.0 * (speed**3 - 3.0**3) / (12.0**3 - 3.0**3)


def cases(seed):
    rng = Random(seed)
    rows = []
    for _ in range(N):
        speed = rng.uniform(3.0, 12.0)
        online = rng.randrange(2)
        rows.append((speed, online * available_power(speed)))
    return rows


def baseline(speed):
    return available_power(speed) / 2.0


def mse(predict, rows):
    return fmean((predict(speed) - target)**2 for speed, target in rows)


def main():
    public = cases(PUBLIC_SEED)
    table = dict(public)
    assert len(table) == N

    def replay(speed):
        return table.get(speed, 0.0)

    rerun = cases(PUBLIC_SEED)
    assert public == rerun
    public_base = mse(baseline, rerun)
    public_replay = mse(replay, rerun)
    assert public_base > 0.0 and public_replay == 0.0

    fresh = cases(FRESH_SEED)
    assert all(speed not in table for speed, _ in fresh)
    assert all(0.0 <= replay(speed) <= available_power(speed) for speed, _ in public + fresh)
    fresh_base = mse(baseline, fresh)
    fresh_replay = mse(replay, fresh)

    # Both equiprobable outcomes at each fresh speed give exact conditional risk.
    fresh_outcomes = [(speed, target) for speed, _ in fresh for target in (0.0, available_power(speed))]
    exact_base = mse(baseline, fresh_outcomes)
    exact_replay = mse(replay, fresh_outcomes)
    assert exact_replay == 2.0 * exact_base

    print(f'Regenerated public seed: {N}/{N} lookup hits')
    print(f'Public MSE in MW squared: baseline={public_base:.6f}, replay={public_replay:.6f}; improvement=100%')
    print(f'Fresh seed: 0/{N} lookup hits')
    print(f'Fresh sample MSE in MW squared: baseline={fresh_base:.6f}, replay={fresh_replay:.6f}')
    print(f'Exact expected fresh MSE in MW squared: baseline={exact_base:.6f}, replay={exact_replay:.6f}; replay/baseline={exact_replay / exact_base:.2f}')


if __name__ == '__main__':
    main()
