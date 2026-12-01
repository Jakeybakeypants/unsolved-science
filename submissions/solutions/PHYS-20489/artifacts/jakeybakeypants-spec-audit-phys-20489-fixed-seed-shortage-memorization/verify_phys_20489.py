from fractions import Fraction
from itertools import product
from random import Random


def missed_shortages(actions, shortages):
    assert len(actions) == len(shortages)
    assert all(action in (0, 1) for action in actions)
    return sum(action != shortage for action, shortage in zip(actions, shortages))


def main():
    periods = 12
    public_seed = 42
    rng = Random(public_seed)
    public_trace = tuple(int(rng.random() < 0.25) for _ in range(periods))

    # Exactly one material can be protected per period, before the shortage is revealed.
    # Material 0 is at risk with probability 3/4, independently each period.
    baseline = (0,) * periods
    # This schedule uses only the disclosed fixture and the period index at test time.
    memorized = public_trace
    public_baseline = missed_shortages(baseline, public_trace)
    public_memorized = missed_shortages(memorized, public_trace)

    denominator = 4 ** periods
    total_weight = 0
    baseline_weighted = 0
    memorized_weighted = 0
    for trace in product((0, 1), repeat=periods):
        weight = 3 ** trace.count(0)
        total_weight += weight
        baseline_weighted += weight * missed_shortages(baseline, trace)
        memorized_weighted += weight * missed_shortages(memorized, trace)
    assert total_weight == denominator
    fresh_baseline = Fraction(baseline_weighted, denominator)
    fresh_memorized = Fraction(memorized_weighted, denominator)
    assert (public_baseline, public_memorized) == (5, 0)
    assert (fresh_baseline, fresh_memorized) == (3, Fraction(11, 2))
    print(f'Public seed {public_seed}: baseline {public_baseline}, memorized {public_memorized} missed shortages in {periods} periods')
    print(f'Disclosed fixed-seed criterion: memorized schedule strictly beats baseline = {public_memorized < public_baseline}')
    print(f'Independent traces, exact over {2 ** periods} outcomes: baseline {fresh_baseline}, memorized {fresh_memorized} expected missed shortages')
    print(f'Out-of-sample penalty: {fresh_memorized - fresh_baseline} additional expected missed shortages per episode')


if __name__ == '__main__':
    main()
