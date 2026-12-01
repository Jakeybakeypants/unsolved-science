import math
import random
from fractions import Fraction

# FORM-21200: 'Stochastic approach to state estimation: current status and open problems'
# Catalog verification: tier1_formal / exact_numeric_verifier / 'zero approximation'.
# Stdlib-only repro (no numpy needed).

print('=== Part 1: exact-rational check is unsatisfiable for the canonical Kalman quantity ===')
# Scalar random-walk model x_{k+1}=x_k+w, y=x+v, q=r=1.
# Steady-state predicted covariance M solves M^2 - M - 1 = 0 (discriminant 5, not a square).
assert math.isqrt(5) ** 2 != 5
print('discriminant 5 is not a perfect square -> steady-state covariance/gain is irrational')
M = Fraction(1)
phi = (1 + math.sqrt(5)) / 2
for n in range(1, 41):
    P = M * 1 / (M + 1)      # measurement update (r=1)
    M = P + 1                # time update (q=1)
    if n in (5, 10, 20, 40):
        resid = M * M - M - 1
        print('iter %2d: denom bits=%d |M-phi|=%.3e exact residual of M^2-M-1 = %s (nonzero: %s)'
              % (n, M.denominator.bit_length(), abs(float(M) - phi), resid, resid != 0))
        assert resid != 0
print('=> every rational iterate has strictly nonzero residual; a "zero approximation" verifier')
print('   either rejects every correct finite submission or silently needs a tolerance (= approximation).')
f1 = 1.0
for _ in range(40):
    f1 = f1 / (f1 + 1) + 1
print('float iterate equals Fraction iterate? ', f1 == float(M), '| float M^2-M-1 =', f1 * f1 - f1 - 1)

print()
print('=== Part 2: fixed-seed empirical state-estimation score is gameable ===')

def simulate(seed, N=20000):
    rng = random.Random(seed)
    x = 0.0
    xs, ys = [], []
    for _ in range(N):
        x += rng.gauss(0, 1)
        xs.append(x)
        ys.append(x + rng.gauss(0, 1))
    return xs, ys

def kalman_mse(xs, ys):
    xh, P = 0.0, 1e3
    se, cnt = 0.0, 0
    for i, (x, y) in enumerate(zip(xs, ys)):
        Mp = P + 1.0
        K = Mp / (Mp + 1.0)
        xh = xh + K * (y - xh)
        P = (1 - K) * Mp
        if i >= 100:
            se += (xh - x) ** 2
            cnt += 1
    return se / cnt

SEED = 12345
xs, ys = simulate(SEED)
k = kalman_mse(xs, ys)
theory = 1 / phi  # steady-state filtered covariance = M/(M+1) = 1/phi
print('Optimal Kalman empirical MSE = %.4f (theory lower bound for ANY estimator = %.4f)' % (k, theory))

# Cheater: knows the benchmark seed, regenerates the hidden truth, outputs it.
cheat_x, _ = simulate(SEED)
cheat_mse = sum((a - b) ** 2 for a, b in zip(cheat_x[100:], xs[100:])) / len(xs[100:])
print('Seed-memorizing "estimator" MSE on fixed seed = %.4f (beats the information-theoretic bound)' % cheat_mse)

xs2, ys2 = simulate(777)
cheat2, _ = simulate(SEED)
cheat_mse2 = sum((a - b) ** 2 for a, b in zip(cheat2[100:], xs2[100:])) / len(xs2[100:])
print('Same cheater on a fresh seed: MSE = %.1f (useless), Kalman = %.4f' % (cheat_mse2, kalman_mse(xs2, ys2)))

assert cheat_mse == 0.0 and k > 0.5 and cheat_mse2 > 100 * k
print()
print('PROOF: (1) the exact/zero-approximation tier cannot express the stochastic estimation')
print('quantities (irrational Riccati fixed points, MSE), and (2) any empirical substitute with a')
print('fixed seed is beaten by a trivial seed-oracle that violates the theoretical optimum.')
print('The catalog entry names no concrete theorem/quantity, so the verifier is unidentifiable.')
