from random import Random

N = 256
PUBLIC_SEED = 20678


def scenarios(seed):
    regimes = [0, 1] * (N // 2)
    Random(seed).shuffle(regimes)
    return regimes


def recovery(left, regime):
    assert isinstance(left, int) and 0 <= left <= 4
    right = 4 - left
    a, b = (16, 8) if regime == 0 else (8, 16)
    return a * left - left * left + b * right - right * right


def replay_score(schedule, regimes):
    assert len(schedule) == len(regimes) == N
    return sum(recovery(left, r) for left, r in zip(schedule, regimes)) / N


def fresh_regime_score(schedule):
    # Integrate out the two equally likely regimes at every case position.
    return sum(recovery(left, r) for left in schedule for r in (0, 1)) / (2 * N)


def main():
    public = scenarios(PUBLIC_SEED)
    baseline = [2] * N
    # Construct the position-indexed schedule offline from the public seed.
    # Replay needs only the stored actions, not the hidden regime at runtime.
    lookup = [4 if r == 0 else 0 for r in public]
    blind_scores = [(recovery(left, 0) + recovery(left, 1)) / 2 for left in range(5)]
    assert blind_scores == [32, 38, 40, 38, 32]
    base_public = replay_score(baseline, public)
    lookup_public = replay_score(lookup, public)
    base_fresh = fresh_regime_score(baseline)
    lookup_fresh = fresh_regime_score(lookup)
    assert replay_score(lookup, scenarios(PUBLIC_SEED)) == lookup_public
    assert (base_public, lookup_public, base_fresh, lookup_fresh) == (40, 48, 40, 32)
    print('Expected recovery by blind left-well allocation:', blind_scores)
    print(f'Public fixed-seed replay: split={base_public:.1f}, lookup={lookup_public:.1f}, relative change={lookup_public / base_public - 1:+.0%}')
    print(f'Exact fresh-regime expectation: split={base_fresh:.1f}, lookup={lookup_fresh:.1f}, relative change={lookup_fresh / base_fresh - 1:+.0%}')


if __name__ == '__main__':
    main()
