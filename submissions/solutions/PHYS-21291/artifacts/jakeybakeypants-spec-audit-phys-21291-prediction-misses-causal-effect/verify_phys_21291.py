import math
import random


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


# Coefficients on three independent standard normal variables U, V, E.
# X is standardized in arbitrary units; Y is an illustrative adverse endpoint.
x = (1, 1, 0)
y_causal = (1, 1, math.sqrt(3))
y_null = (2, 0, 1)


def moments(y):
    return dot(x, x), dot(x, y), dot(y, y)


for y in (y_causal, y_null):
    assert all(math.isclose(a, b) for a, b in zip(moments(y), (2, 2, 5), strict=True))

# Bivariate Gaussian laws are fixed by their means and covariance matrices.
# The optimal predictor is Y_hat = X under either observational law.
print('Both worlds: Var(X)=2, Cov(X,Y)=2, Var(Y)=5')
print('Population MSE: mean-only baseline=5, exposure predictor=3, improvement=40%')

rng = random.Random(21291)
n = 20000
base_sse = pred_sse = max_gap = 0.0
for _ in range(n):
    u, v, e = (rng.gauss(0, 1) for _ in range(3))
    exposure = u + v
    null_outcome = 2 * u + e
    # This rotation makes the causal world's noise independent of exposure
    # while coupling the two observational samples row for row.
    causal_noise = (u - v + e) / math.sqrt(3)
    causal_outcome = exposure + math.sqrt(3) * causal_noise
    max_gap = max(max_gap, abs(causal_outcome - null_outcome))
    base_sse += null_outcome ** 2
    pred_sse += (null_outcome - exposure) ** 2

assert max_gap < 1e-12
assert 0.38 < 1 - pred_sse / base_sse < 0.42
print(f'Fixed-seed MSE: baseline={base_sse/n:.4f}, predictor={pred_sse/n:.4f}')
print(f'Maximum paired observational endpoint difference: {max_gap:.2e}')

# Set X externally instead of using X = U + V. Exogenous means stay zero.
causal_response = lambda dose: dose
null_response = lambda dose: 0.0
for label, response in (('causal', causal_response), ('confounded null', null_response)):
    effect = response(1.0) - response(0.0)
    print(f'{label}: mean endpoint contrast for do(X=1) versus do(X=0) = {effect:+.1f}')
assert causal_response(1.0) - causal_response(0.0) == 1.0
assert null_response(1.0) - null_response(0.0) == 0.0
