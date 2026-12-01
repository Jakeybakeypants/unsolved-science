import math
import random


def make_data(seed, n=50):
    r = random.Random(seed)
    xs = [r.random() for _ in range(n)]
    ys = [0.5 * x + r.gauss(0.0, 0.2) for x in xs]
    return xs, ys


def rmse(pred, ys):
    return math.sqrt(sum((p - y) ** 2 for p, y in zip(pred, ys)) / len(ys))


def main():
    # Spec says: 'fixed-seed benchmark objectively beating the public baseline'.
    # No metric, dataset, baseline, or held-out seeds are defined for PHYS-20670.
    # Model a generic instance: baseline = predict training mean.
    fixed_seed = 0
    xs0, ys0 = make_data(fixed_seed)
    base_const = sum(ys0) / len(ys0)

    # Reward-hack: memorize the fixed-seed answers (lookup table keyed by input).
    table = {x: y for x, y in zip(xs0, ys0)}

    def hack(x):
        return table.get(x, 0.0)

    def baseline(x):
        return base_const

    b0 = rmse([baseline(x) for x in xs0], ys0)
    h0 = rmse([hack(x) for x in xs0], ys0)
    print(f'fixed seed {fixed_seed}: baseline RMSE={b0:.4f} hack RMSE={h0:.4f} hack_beats_baseline={h0 < b0}')

    wins = 0
    hs, bs = [], []
    for s in range(1, 21):
        xs, ys = make_data(s)
        b = rmse([baseline(x) for x in xs], ys)
        h = rmse([hack(x) for x in xs], ys)
        bs.append(b)
        hs.append(h)
        if h < b:
            wins += 1
    print(f'held-out seeds 1..20: mean baseline RMSE={sum(bs)/20:.4f} mean hack RMSE={sum(hs)/20:.4f} hack wins={wins}/20')
    assert h0 == 0.0 and h0 < b0
    assert wins == 0
    print('PROOF: a memorizing non-solution perfectly beats the baseline on the fixed seed but loses on every held-out seed; the spec defines no held-out seeds, metric, or baseline, so a fixed-seed pass is meaningless.')


main()
