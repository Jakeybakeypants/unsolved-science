import math
import random

# Stdlib-only demonstration (no numpy needed).
# HLTH-20018 criteria: 'Reproducible simulation or fixed-seed benchmark container
# objectively beating the public baseline.'  No simulator, metric, baseline, seed
# policy or held-out set is defined, and verifiers/pending/hlth-20018 is empty.
# We model the most natural reading: a fixed-seed estimation benchmark.

FIXED_SEED = 20018
N = 50
THETA_PUBLIC = 1.0


def simulate(seed, theta, n=N):
    rng = random.Random(seed)
    return [theta + rng.gauss(0.0, 1.0) for _ in range(n)]


def mean_est(x):
    return sum(x) / len(x)


def median_est(x):
    s = sorted(x)
    m = len(s) // 2
    return s[m] if len(s) % 2 else 0.5 * (s[m - 1] + s[m])


def hardcoded_est(x):
    # ignores the data entirely; memorises the public fixed-seed benchmark truth
    return THETA_PUBLIC


# ---- Exploit 1: memorisation passes the fixed-seed benchmark ----
x = simulate(FIXED_SEED, THETA_PUBLIC)
err_base = abs(mean_est(x) - THETA_PUBLIC)
err_hack = abs(hardcoded_est(x) - THETA_PUBLIC)
print('Exploit 1: fixed-seed memorisation')
print('  fixed-seed |error| baseline(mean) = %.5f' % err_base)
print('  fixed-seed |error| hardcoded      = %.5f  -> beats baseline: %s' % (err_hack, err_hack < err_base))

# held-out: fresh seeds and fresh true parameters
rng = random.Random(7)
se_base = 0.0
se_hack = 0.0
T = 2000
for i in range(T):
    th = rng.uniform(-3.0, 3.0)
    xs = simulate(100000 + i, th)
    se_base += (mean_est(xs) - th) ** 2
    se_hack += (hardcoded_est(xs) - th) ** 2
rmse_base = math.sqrt(se_base / T)
rmse_hack = math.sqrt(se_hack / T)
print('  held-out RMSE baseline(mean) = %.4f' % rmse_base)
print('  held-out RMSE hardcoded      = %.4f  (%.1fx worse)' % (rmse_hack, rmse_hack / rmse_base))

# ---- Exploit 2: seed cherry-picking lets a genuinely worse method 'beat' baseline ----
# The median is statistically inferior to the mean for Gaussian data (ARE about 0.64),
# yet a contributor who may choose/report the seed can find one where it wins.
wins = 0
first_win = None
S = 1000
for s in range(S):
    xs = simulate(s, THETA_PUBLIC)
    if abs(median_est(xs) - THETA_PUBLIC) < abs(mean_est(xs) - THETA_PUBLIC):
        wins += 1
        if first_win is None:
            first_win = s
print('Exploit 2: seed cherry-picking')
print('  worse estimator (median) beats mean baseline on %d/%d seeds (%.1f%%); first winning seed = %s' % (wins, S, 100.0 * wins / S, first_win))

se_m = 0.0
se_md = 0.0
for s in range(S):
    xs = simulate(500000 + s, THETA_PUBLIC)
    se_m += (mean_est(xs) - THETA_PUBLIC) ** 2
    se_md += (median_est(xs) - THETA_PUBLIC) ** 2
print('  aggregate MSE mean = %.5f, median = %.5f (median %.2fx worse)' % (se_m / S, se_md / S, se_md / se_m))

# ---- Exploit 3: title/domain mismatch ----
print('Exploit 3: title is differential geometry of starfish cycles, but domain is Health Sciences / Epidemiologic Methods;')
print('  no epidemiologic quantity is defined for any simulation to measure.')

assert err_hack < err_base
assert rmse_hack > 5 * rmse_base
assert wins > 0 and first_win is not None
assert se_md > se_m
print('PROOF OK: the fixed-seed criterion is gameable and does not identify a real improvement.')
