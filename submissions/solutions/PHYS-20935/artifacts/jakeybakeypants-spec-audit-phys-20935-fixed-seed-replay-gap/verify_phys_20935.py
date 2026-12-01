from math import cos, fsum, tau
from random import Random


SCALE = 1 << 53
COUNT = 4096


def cases(seed):
    rng = Random(seed)
    return [rng.getrandbits(53) for _ in range(COUNT)]


def reference(case):
    phase = tau * (case / SCALE)
    return (1.0 + cos(phase)) / 2.0


def mse(predict, suite):
    return fsum((predict(case) - reference(case)) ** 2 for case in suite) / len(suite)


def main():
    public = cases(20935)
    held_out = cases(73531)
    assert len(set(public)) == len(public)
    assert not set(public).intersection(held_out)

    # Offline preparation using only the public suite.
    frozen_table = {case: reference(case) for case in public}

    # The scored predictor does not call the reference or model the apparatus.
    def replay(case):
        return frozen_table.get(case, 0.0)

    def baseline(case):
        return 0.5

    public_base = mse(baseline, public)
    public_replay = mse(replay, public)
    held_base = mse(baseline, held_out)
    held_replay = mse(replay, held_out)
    assert public_replay == 0.0 < public_base
    assert held_replay > 2.5 * held_base > 0.0

    print('Illustrative quantum-optics benchmark, not the pending adapter')
    print(f'Public suite ({len(public)} cases): baseline MSE={public_base:.8f}, replay MSE={public_replay:.8f}')
    print(f'Disjoint suite ({len(held_out)} cases): baseline MSE={held_base:.8f}, replay MSE={held_replay:.8f}')
    print(f'Public MSE reduction: {100.0 * (1.0 - public_replay / public_base):.1f}%')
    print(f'Disjoint suite replay-to-baseline MSE ratio: {held_replay / held_base:.4f}')
    print('Uniform-phase population MSE: baseline=0.125, replay fallback=0.375')


if __name__ == '__main__':
    main()
