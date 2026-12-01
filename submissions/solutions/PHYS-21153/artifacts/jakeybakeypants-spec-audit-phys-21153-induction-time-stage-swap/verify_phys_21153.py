from bisect import bisect_right
from math import exp, expm1, fsum, sqrt
from random import Random


def induction_cdf(t, nucleation_hazard, detection_delay_hazard):
    a, b = nucleation_hazard, detection_delay_hazard
    return 1.0 - (b * exp(-a * t) - a * exp(-b * t)) / (b - a)


def rmse(predicted, observed):
    return sqrt(fsum((p - o) ** 2 for p, o in zip(predicted, observed)) / len(observed))


slow, fast = 0.01, 0.20
rng = Random(21153)
n = 50000
samples = sorted(rng.expovariate(slow) + rng.expovariate(fast) for _ in range(n))
times = list(range(2, 101, 2))
observed = [bisect_right(samples, t) / n for t in times]
model_a = [induction_cdf(t, slow, fast) for t in times]
model_b = [induction_cdf(t, fast, slow) for t in times]
mean_induction = 1.0 / slow + 1.0 / fast
baseline = [-expm1(-t / mean_induction) for t in times]
score_a, score_b, score_base = (rmse(curve, observed) for curve in (model_a, model_b, baseline))
gap = max(abs(a - b) for a, b in zip(model_a, model_b))
assert gap == 0.0
assert score_a == score_b < score_base
assert fast / slow == 20.0
print('Illustrative benchmark against synthetic data, not a published verifier run')
print(f'Maximum population induction CDF gap on grid: {gap:.3e}')
print(f'Fixed-seed induction CDF RMSE: A={score_a:.6f}, B={score_b:.6f}, same-mean exponential baseline={score_base:.6f}')
print(f'Nucleation hazards per second: A={slow:.3f}, B={fast:.3f}, ratio={fast / slow:.1f}')
print(f'Fraction nucleated by 10 s: A={-expm1(-10 * slow):.4%}, B={-expm1(-10 * fast):.4%}')
print(f'Fraction detected by 10 s in both models: {induction_cdf(10, slow, fast):.4%}')
