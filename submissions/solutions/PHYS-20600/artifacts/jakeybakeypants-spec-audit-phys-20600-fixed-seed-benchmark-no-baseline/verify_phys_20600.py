import random
import math

FIXED_SEED = 12345
N = 200


def make(seed, n=N):
    r = random.Random(seed)
    xs = [r.uniform(0.0, 1.0) for _ in range(n)]
    ys = [3.0 * x + 0.5 * math.sin(8.0 * x) + r.gauss(0.0, 0.3) for x in xs]
    return xs, ys


def rmse(pred, ys):
    return math.sqrt(sum((p - y) ** 2 for p, y in zip(pred, ys)) / len(ys))


def ols_fit(xs, ys):
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    b = sxy / sxx
    a = my - b * mx
    return a, b


# Stand-in for the unspecified 'public baseline': a plain linear fit.
fx, fy = make(FIXED_SEED)
a, b = ols_fit(fx, fy)


def baseline(xs):
    return [a + b * x for x in xs]


# Reward-hacking 'submission': memorises the fixed-seed benchmark outputs.
memo = {x: y for x, y in zip(fx, fy)}


def cheater(xs):
    return [memo.get(x, 0.0) for x in xs]


b_fixed = rmse(baseline(fx), fy)
c_fixed = rmse(cheater(fx), fy)
print('Fixed-seed benchmark (seed=%d):' % FIXED_SEED)
print('  baseline RMSE = %.4f' % b_fixed)
print('  memoriser RMSE = %.4f' % c_fixed)
print('  memoriser beats baseline on fixed seed:', c_fixed < b_fixed)

bs = []
cs = []
for s in range(1, 21):
    xs, ys = make(s)
    bs.append(rmse(baseline(xs), ys))
    cs.append(rmse(cheater(xs), ys))
mb = sum(bs) / len(bs)
mc = sum(cs) / len(cs)
print('Fresh seeds 1-20 (mean RMSE):')
print('  baseline  = %.4f' % mb)
print('  memoriser = %.4f' % mc)
print('  memoriser worse than baseline on fresh data:', mc > mb)

assert c_fixed < b_fixed
assert mc > mb
print('PROOF: fixed-seed pass criterion is satisfied by a zero-science lookup table (RMSE %.2f vs %.2f) that fails out of sample (%.2f vs %.2f).' % (c_fixed, b_fixed, mc, mb))
