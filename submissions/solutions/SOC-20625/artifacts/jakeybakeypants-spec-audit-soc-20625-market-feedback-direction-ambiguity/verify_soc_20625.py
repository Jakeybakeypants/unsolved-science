from math import sqrt
from random import Random

PERSISTENCE = 0.7
COUPLING = 0.8
NOISE = 0.6


def market_first(previous, u, v, market_innovation=None):
    market, uptake = previous
    x = u if market_innovation is None else market_innovation
    return PERSISTENCE * market + x, PERSISTENCE * uptake + COUPLING * x + NOISE * v


def uptake_first(previous, w, z, market_innovation=None):
    market, uptake = previous
    x = COUPLING * w + NOISE * z if market_innovation is None else market_innovation
    return PERSISTENCE * market + x, PERSISTENCE * uptake + w


def main():
    rng = Random(20625)
    a = b = (0.0, 0.0)
    path_gap = sse_a = sse_b = effect_a = effect_b = 0.0
    count = 20000
    for _ in range(count):
        u, v = rng.gauss(0, 1), rng.gauss(0, 1)
        w, z = COUPLING * u + NOISE * v, NOISE * u - COUPLING * v
        next_a = market_first(a, u, v)
        next_b = uptake_first(b, w, z)
        path_gap = max(path_gap, *(abs(x - y) for x, y in zip(next_a, next_b)))
        pred_a = PERSISTENCE * a[1] + COUPLING * (next_a[0] - PERSISTENCE * a[0])
        pred_b = PERSISTENCE * b[1] + COUPLING * (next_a[0] - PERSISTENCE * b[0])
        sse_a += (next_a[1] - pred_a) ** 2
        sse_b += (next_a[1] - pred_b) ** 2
        effect_a += market_first(a, u, v, 1.0)[1] - market_first(a, u, v, 0.0)[1]
        effect_b += uptake_first(b, w, z, 1.0)[1] - uptake_first(b, w, z, 0.0)[1]
        a, b = next_a, next_b
    rmse_a, rmse_b = sqrt(sse_a / count), sqrt(sse_b / count)
    effect_a, effect_b = effect_a / count, effect_b / count
    print(f'Observed steps: {count}; maximum coupled trajectory gap: {path_gap:.3e}')
    print(f'Observational uptake prediction RMSE: market-first={rmse_a:.9f}, uptake-first={rmse_b:.9f}')
    print(f'Uptake effect of changing the assigned market innovation from 0 to 1: market-first={effect_a:.9f}, uptake-first={effect_b:.9f}')
    assert path_gap < 1e-12 and abs(rmse_a - rmse_b) < 1e-12
    assert abs(effect_a - 0.8) < 1e-12 and effect_b == 0.0


if __name__ == '__main__':
    main()
