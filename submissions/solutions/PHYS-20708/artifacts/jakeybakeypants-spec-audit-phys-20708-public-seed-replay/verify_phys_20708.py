from hashlib import sha256

PUBLIC_SEED = 20708
CASES = range(128)
BLIND_SEEDS = range(PUBLIC_SEED + 1, PUBLIC_SEED + 65)


def reference(seed, case):
    key = f'{seed}:{case // 2}'.encode('ascii')
    bit = sha256(key).digest()[0] & 1
    return bit ^ (case % 2)


public_answers = tuple(reference(PUBLIC_SEED, case) for case in CASES)


def replay(seed, case):
    return public_answers[case] if seed == PUBLIC_SEED else 0


def baseline(seed, case):
    return 0.5


def mse(predict, seeds):
    return sum(
        (predict(seed, case) - reference(seed, case)) ** 2
        for seed in seeds for case in CASES
    ) / (len(seeds) * len(CASES))


def main():
    public = (PUBLIC_SEED,)
    assert all(replay(PUBLIC_SEED, case) == reference(PUBLIC_SEED, case) for case in CASES)
    scores = tuple((mse(predict, public), mse(predict, BLIND_SEEDS))
                   for predict in (baseline, reference, replay))
    assert scores == ((0.25, 0.25), (0.0, 0.0), (0.0, 0.5))
    print('Synthetic acceptance-rule test; not a reactor model or adapter invocation.')
    print(f'Public cases: {len(CASES)}; held-out cases: {len(BLIND_SEEDS) * len(CASES)}')
    print('Candidate          Public MSE   Held-out MSE')
    for name, (seen, blind) in zip(('baseline', 'reference', 'replay'), scores):
        print(f'{name:16s}   {seen:10.3f}   {blind:12.3f}')
    print('Replay matches all public reference outputs and beats baseline, but doubles baseline loss on held-out cases.')


if __name__ == '__main__':
    main()
