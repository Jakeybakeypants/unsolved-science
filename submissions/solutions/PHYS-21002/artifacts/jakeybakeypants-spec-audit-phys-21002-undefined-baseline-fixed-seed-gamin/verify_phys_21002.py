import math
import random

# PHYS-21002 spec-audit repro. Standard library only (math, random).
# The spec: tier2_simulation / docker_benchmark, criteria 'Reproducible simulation or
# fixed-seed benchmark container objectively beating the public baseline'.
# The paper is a 2-page abstract on soil-bacteria biodegradation of organophosphorus
# pollutants. It defines no simulator, observable, baseline, metric, margin or seed policy.
# Two concrete, code-demonstrable consequences are shown below.


def simulate(qmax, Ks, Y, kd, S0, X0, hours=24, sub=20):
    h = 1.0 / sub

    def f(S, X):
        S = max(S, 0.0)
        r = qmax * X * S / (Ks + S)
        return -r, Y * r - kd * X

    S, X = S0, X0
    out = [S]
    for _ in range(hours):
        for _ in range(sub):
            a1, b1 = f(S, X)
            a2, b2 = f(S + 0.5 * h * a1, X + 0.5 * h * b1)
            a3, b3 = f(S + 0.5 * h * a2, X + 0.5 * h * b2)
            a4, b4 = f(S + h * a3, X + h * b3)
            S += h * (a1 + 2 * a2 + 2 * a3 + a4) / 6.0
            X += h * (b1 + 2 * b2 + 2 * b3 + b4) / 6.0
        out.append(max(S, 0.0))
    return out


def rmse(a, b):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)) / len(a))


print('=== PART 1: unidentifiable parameters (observable = pollutant conc. only) ===')
# With no growth yield (Y=0, kd=0), the substrate trajectory depends on qmax*X0 only.
A = simulate(qmax=1.2, Ks=3.0, Y=0.0, kd=0.0, S0=10.0, X0=0.5)
B = simulate(qmax=0.6, Ks=3.0, Y=0.0, kd=0.0, S0=10.0, X0=1.0)
maxdiff = max(abs(x - y) for x, y in zip(A, B))
print('Set A: qmax=1.2, X0=0.5   Set B: qmax=0.6, X0=1.0 (2x different qmax and biomass)')
print('max |S_A(t)-S_B(t)| over 25 time points = %.3e mg/L' % maxdiff)
assert maxdiff < 1e-9
print('=> Distinct biochemical parameter sets give identical scored output; the spec fixes neither X0 nor qmax.')

print()
print('=== PART 2: fixed-seed benchmark vs an undefined public baseline ===')
S0, X0, qmax, Ks, Y, kd = 10.0, 0.5, 1.2, 3.0, 0.4, 0.02
truth = simulate(qmax, Ks, Y, kd, S0, X0)

# 'Public baseline': the same model with qmax mis-specified by +10%.
base = simulate(qmax * 1.10, Ks, Y, kd, S0, X0)
r_base_true = rmse(base, truth)

# 'Candidate': a model with NO genuine advantage, with qmax scaled by f<1 chosen by
# bisection so its noise-free error equals the baseline's (equal true skill).
lo, hi = 0.3, 1.0
for _ in range(60):
    mid = 0.5 * (lo + hi)
    g = rmse(simulate(qmax * mid, Ks, Y, kd, S0, X0), truth) - r_base_true
    if g > 0:
        lo = mid
    else:
        hi = mid
f_c = 0.5 * (lo + hi)
cand = simulate(qmax * f_c, Ks, Y, kd, S0, X0)
r_cand_true = rmse(cand, truth)
print('noise-free RMSE baseline  = %.5f mg/L' % r_base_true)
print('noise-free RMSE candidate = %.5f mg/L (qmax factor %.4f; equal true skill)' % (r_cand_true, f_c))
assert abs(r_cand_true - r_base_true) / r_base_true < 1e-6

sigma = 1.0  # synthetic measurement noise on the 'benchmark' data
margin_req = 0.03  # a plausible 'objectively beating' margin
cand_wins = 0
base_wins = 0
best = None
for seed in range(500):
    rng = random.Random(seed)
    data = [t + rng.gauss(0.0, sigma) for t in truth]
    rb = rmse(base, data)
    rc = rmse(cand, data)
    m = (rb - rc) / rb
    if m >= margin_req:
        cand_wins += 1
        if best is None or m > best[1]:
            best = (seed, m, rb, rc)
    if -m >= margin_req:
        base_wins += 1

print('Over 500 seeds: candidate beats baseline by >= %.0f%% on %d seeds; baseline beats candidate by >= %.0f%% on %d seeds.'
      % (margin_req * 100, cand_wins, margin_req * 100, base_wins))
assert cand_wins > 0 and base_wins > 0
seed, m, rb, rc = best
print('Cherry-picked seed=%d: baseline RMSE %.4f vs candidate RMSE %.4f -> %.1f%% "improvement" with zero true skill gain.'
      % (seed, rb, rc, m * 100))
print('=> With the seed, noise, data generator and baseline unspecified, and compute on contributor_local,')
print('   the pass/fail verdict is determined by seed selection rather than model quality.')
print('RESULT: loophole demonstrated')
