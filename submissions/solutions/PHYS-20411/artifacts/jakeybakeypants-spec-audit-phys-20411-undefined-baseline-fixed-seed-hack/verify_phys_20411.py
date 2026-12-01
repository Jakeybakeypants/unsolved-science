import math
import random

# Toy stand-in for the unspecified PHYS-20411 'fixed-seed benchmark container'.
# The spec gives no metric, no baseline, no seed policy and no held-out data, so
# any concrete benchmark must be invented. This shows that a zero-science
# submission 'objectively beats the public baseline' under the stated criteria.

N = 40
SIGMA = 0.15
FIXED_SEED = 42
CONC = [10 ** (-2 + 4 * i / (N - 1)) for i in range(N)]


def truth(c):
    # Hill dose-response, EC50 = 10, slope = 1 (effect of a contaminant)
    return c / (c + 10.0)


def benchmark_targets(seed):
    rng = random.Random(seed)
    return [truth(c) + rng.gauss(0.0, SIGMA) for c in CONC]


def rmse(pred, y):
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(pred, y)) / len(y))


def oracle_baseline():
    # Best possible mechanistic model: knows the exact generating curve.
    return [truth(c) for c in CONC]


def const_baseline():
    m = sum(truth(c) for c in CONC) / N
    return [m] * N


# 'Submission' with zero scientific content: replays the fixed-seed noise realisation.
MEMO = benchmark_targets(FIXED_SEED)


def hack():
    return list(MEMO)


def main():
    y_fixed = benchmark_targets(FIXED_SEED)
    r_hack_fixed = rmse(hack(), y_fixed)
    r_oracle_fixed = rmse(oracle_baseline(), y_fixed)
    r_const_fixed = rmse(const_baseline(), y_fixed)
    print('--- Fixed-seed benchmark (seed=%d) ---' % FIXED_SEED)
    print('constant baseline RMSE      : %.4f' % r_const_fixed)
    print('oracle mechanistic RMSE     : %.4f (noise floor ~ sigma=%.2f)' % (r_oracle_fixed, SIGMA))
    print('memorised-noise hack RMSE   : %.6f' % r_hack_fixed)
    assert r_hack_fixed < 1e-12 < r_oracle_fixed
    assert r_hack_fixed < r_oracle_fixed < r_const_fixed

    seeds = list(range(1000, 1200))
    h = []
    o = []
    c = []
    for s in seeds:
        y = benchmark_targets(s)
        h.append(rmse(hack(), y))
        o.append(rmse(oracle_baseline(), y))
        c.append(rmse(const_baseline(), y))
    mh = sum(h) / len(h)
    mo = sum(o) / len(o)
    mc = sum(c) / len(c)
    print('--- 200 fresh seeds ---')
    print('constant baseline mean RMSE : %.4f' % mc)
    print('oracle mechanistic mean RMSE: %.4f' % mo)
    print('memorised-noise hack mean   : %.4f (expected ~ sqrt(2)*sigma = %.4f)' % (mh, math.sqrt(2) * SIGMA))
    assert mh > mo
    print()
    print('RESULT: the hack beats even a perfect-knowledge oracle on the fixed seed')
    print('(%.4f vs %.4f, an impossible win for any real model) but loses by %.0f%% on fresh seeds.'
          % (r_hack_fixed, r_oracle_fixed, 100 * (mh / mo - 1)))
    print('The criterion "objectively beating the public baseline" is therefore satisfiable with no science.')
    print('Baseline choice alone changes the bar by %.1fx (constant %.3f vs oracle %.3f), and none is specified.'
          % (mc / mo, mc, mo))


main()
