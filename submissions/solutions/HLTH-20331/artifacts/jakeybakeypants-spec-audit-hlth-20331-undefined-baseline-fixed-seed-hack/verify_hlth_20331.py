import random
import math

# Stdlib-only demonstration (no numpy/scipy needed).
# HLTH-20331: tier2_simulation / docker_benchmark, criteria = 'Reproducible simulation or
# fixed-seed benchmark container objectively beating the public baseline.'
# The statement names no dataset, no outcome definition, no metric, no baseline, no seed
# policy, and no held-out evaluation. Two concrete exploits follow.

# ---------------------------------------------------------------
# Exploit 1: fixed-seed memorisation 'beats' any baseline
# ---------------------------------------------------------------
P_IUD = 0.005      # intrauterine death prevalence per birth (illustrative)
N = 20000
BENCH_SEED = 0     # the 'fixed seed' of the benchmark container

def cohort(seed, n=N, p=P_IUD):
    rng = random.Random(seed)
    return [1 if rng.random() < p else 0 for _ in range(n)]

def brier(pred, y):
    return sum((a - b) ** 2 for a, b in zip(pred, y)) / len(y)

bench = cohort(BENCH_SEED)
baseline_pred = [P_IUD] * N          # an honest 'public baseline' (prevalence)
memorised = list(bench)              # hack: hard-code the labels of the fixed-seed cohort

b_base = brier(baseline_pred, bench)
b_hack = brier(memorised, bench)
print('Fixed-seed benchmark  : baseline Brier=%.6f  memoriser Brier=%.6f' % (b_base, b_hack))
assert b_hack < b_base * 1e-6, 'memoriser should look perfect on the fixed seed'

fresh_hack = []
fresh_base = []
for s in range(1, 9):
    y = cohort(s)
    fresh_hack.append(brier(memorised, y))
    fresh_base.append(brier(baseline_pred, y))
mh = sum(fresh_hack) / len(fresh_hack)
mb = sum(fresh_base) / len(fresh_base)
print('Fresh seeds 1-8      : baseline Brier=%.6f  memoriser Brier=%.6f' % (mb, mh))
assert mh > mb, 'memoriser must be WORSE than baseline out of sample'
print('=> memoriser is perfect in-benchmark (Brier 0) yet %.1fx worse than baseline on fresh data;' % (mh / mb))
print('   a fixed-seed criterion with no held-out seeds cannot distinguish it from a real model.')

# ---------------------------------------------------------------
# Exploit 2: the observable 'intrauterine death' is not defined, so the
# rate can be 'improved' by redefinition alone (same simulated data).
# Polish/registry practice (>=22 wk or >=500 g) vs WHO-international (>=28 wk),
# and denominators (total births vs live births) give different 'rates'.
# ---------------------------------------------------------------
rng = random.Random(2024)
M = 400000
still_ga = []    # gestational ages of stillbirths
live_early = 0   # live births between 22 and 27 wk
live_total = 0
for _ in range(M):
    if rng.random() < 0.0045:
        if rng.random() < 0.28:
            still_ga.append(rng.randint(22, 27))
        else:
            still_ga.append(rng.randint(28, 41))
    else:
        live_total += 1
        if rng.random() < 0.006:
            live_early += 1

S22 = len(still_ga)
S28 = sum(1 for g in still_ga if g >= 28)
total22 = S22 + live_total
total28 = S28 + live_total - live_early

rate_baseline = 1000.0 * S22 / total22          # >=22 wk, per 1000 total births
rate_gamed = 1000.0 * S28 / total28             # >=28 wk, per 1000 total births
rate_live = 1000.0 * S28 / (live_total - live_early)  # >=28 wk, per 1000 live births
print('Rate per 1000 total births, >=22 wk : %.3f' % rate_baseline)
print('Rate per 1000 total births, >=28 wk : %.3f' % rate_gamed)
print('Rate per 1000 live births,  >=28 wk : %.3f' % rate_live)
red = 100.0 * (rate_baseline - rate_gamed) / rate_baseline
print('Apparent "improvement over baseline" from definition change alone: %.1f%%' % red)
assert red > 20.0, 'definition switch alone should yield >20% apparent reduction'
print('PROOF: no real intervention, identical underlying events, yet the baseline is "beaten" by %.1f%%.' % red)
