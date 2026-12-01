import random
import math

FIXED_SEED = 12345
N = 200
THETA = 1.7


def make_instance(seed, n=N):
    r = random.Random(seed)
    xs = [r.uniform(-1.0, 1.0) for _ in range(n)]
    ys = [THETA * x + r.gauss(0.0, 1.0) for x in xs]
    return xs, ys


def mse(pred, ys):
    return sum((p - y) ** 2 for p, y in zip(pred, ys)) / len(ys)


def baseline(xs, train_xs, train_ys):
    # honest public baseline: least squares slope fit on separate training data
    sxx = sum(x * x for x in train_xs)
    sxy = sum(x * y for x, y in zip(train_xs, train_ys))
    b = sxy / sxx
    return [b * x for x in xs]


def overfit_submission(xs, seed_guess):
    # gaming submission: regenerates the fixed-seed instance and returns the labels
    _, ys = make_instance(seed_guess)
    return list(ys)


def main():
    tr_x, tr_y = make_instance(999)
    xs, ys = make_instance(FIXED_SEED)
    base_fixed = mse(baseline(xs, tr_x, tr_y), ys)
    hack_fixed = mse(overfit_submission(xs, FIXED_SEED), ys)
    print('fixed-seed baseline MSE   :', round(base_fixed, 4))
    print('fixed-seed memorizer MSE  :', round(hack_fixed, 4))
    print('memorizer beats baseline on fixed seed:', hack_fixed < base_fixed)

    base_h = []
    hack_h = []
    for s in range(1, 51):
        hx, hy = make_instance(100000 + s)
        base_h.append(mse(baseline(hx, tr_x, tr_y), hy))
        hack_h.append(mse(overfit_submission(hx, FIXED_SEED), hy))
    mb = sum(base_h) / len(base_h)
    mh = sum(hack_h) / len(hack_h)
    print('held-out mean baseline MSE :', round(mb, 4))
    print('held-out mean memorizer MSE:', round(mh, 4))
    print('memorizer worse than baseline on fresh seeds:', mh > mb)
    assert hack_fixed < 1e-12 < base_fixed
    assert mh > 1.5 * mb
    print('PROOF: a fixed-seed container criterion with no defined metric/baseline/held-out seeds is gameable by memorization')


main()
