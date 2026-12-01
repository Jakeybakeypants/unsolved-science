from collections import Counter
from fractions import Fraction
from math import comb


def main():
    # Each observable pair is (baseline, follow-up with the module).
    # A score of 1 denotes meeting a fixed creative-thinking threshold.
    pairs = [(0, 0)] * 15 + [(0, 1)] * 35 + [(1, 0)] * 10 + [(1, 1)] * 40
    baseline, treated = zip(*pairs)
    n = len(pairs)
    counts = Counter(pairs)
    gain = Fraction(sum(treated) - sum(baseline), n)
    up, down = counts[0, 1], counts[1, 0]
    discordant = up + down
    p = Fraction(2 * sum(comb(discordant, k) for k in range(min(up, down) + 1)), 2**discordant)
    print(f'Exact paired counts: {sorted(counts.items())}')
    print(f'Exact observed gain: {gain}; two-sided exact paired sign-test p = {p} ({float(p):.6g})')
    assert gain == Fraction(1, 4) and p < Fraction(1, 1000)

    def causal_effect(without_module):
        # The untreated follow-up is unobserved for every learner.
        return Fraction(sum(y1 - y0 for y1, y0 in zip(treated, without_module)), n)

    effects = [causal_effect(y0) for y0 in [(0,) * n, treated, (1,) * n]]
    assert effects == [Fraction(3, 4), Fraction(0), Fraction(-1, 4)]
    for label, effect in zip(('beneficial', 'null', 'harmful'), effects):
        print(f'{label}: identical observed pairs and p-value; causal effect = {effect}')
    attainable = {causal_effect((1,) * k + (0,) * (n - k)) for k in range(n + 1)}
    assert len(attainable) == 101
    assert (min(attainable), max(attainable)) == (Fraction(-1, 4), Fraction(3, 4))
    print(f'Sharp endpoint bounds from the observed pairs alone: [{min(attainable)}, {max(attainable)}]')


if __name__ == '__main__':
    main()
