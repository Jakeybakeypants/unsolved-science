import math
import random

# PHYS-20836 spec audit: tier2_simulation / docker_benchmark, criteria =
# 'Reproducible simulation or fixed-seed benchmark container objectively
# beating the public baseline.'
# Pure stdlib (no numpy needed).
#
# Defects demonstrated:
#  (A) Fixed seed + undefined baseline/metric/plant model: a memorized
#      open-loop dosing schedule 'beats the baseline' on the fixed seed but is
#      worse than baseline on fresh seeds.
#  (B) Observable conflation: NH4-only removal vs total-nitrogen (TN) removal.
#      Anammox stoichiometry makes NH4 removal ~100% while TN removal <= ~89%.

N = 48
NIN = 40.0  # mg N/L nominal influent


def disturbance(seed):
    r = random.Random(seed)
    return [max(0.4, 1.0 + 0.3 * r.gauss(0.0, 1.0)) for _ in range(N)]


def mean_effluent_tn(u, d):
    # toy plant: effluent TN penalised by mismatch of carbon dose to load
    total = 0.0
    for ut, dt in zip(u, d):
        load = NIN * dt
        e = load * (0.1 + 2.0 * ((ut - dt) / dt) ** 2)
        total += min(load, e)
    return total / N


FIXED_SEED = 0
baseline = [1.0] * N                      # generic constant-dose controller
memorized = disturbance(FIXED_SEED)       # open-loop schedule copied from the fixed seed

d0 = disturbance(FIXED_SEED)
b0 = mean_effluent_tn(baseline, d0)
m0 = mean_effluent_tn(memorized, d0)
print("FIXED SEED %d: baseline effluent TN = %.3f mg/L, memorized = %.3f mg/L" % (FIXED_SEED, b0, m0))
print("  -> memorized 'beats baseline' by %.1f%%" % (100.0 * (b0 - m0) / b0))

fb = 0.0
fm = 0.0
K = 200
wins = 0
for s in range(1, K + 1):
    d = disturbance(s)
    bb = mean_effluent_tn(baseline, d)
    mm = mean_effluent_tn(memorized, d)
    fb += bb
    fm += mm
    if mm < bb:
        wins += 1
fb /= K
fm /= K
print("FRESH SEEDS (n=%d): baseline = %.3f, memorized = %.3f, memorized wins in %d/%d" % (K, fb, fm, wins, K))
print("  -> memorized is %.1f%% WORSE than baseline out of sample" % (100.0 * (fm - fb) / fb))

assert m0 < b0 * 0.5, "fixed-seed exploit should clearly beat baseline"
assert fm > fb, "memorized schedule should lose on fresh seeds"

# (B) Metric conflation: anammox stoichiometry (Strous et al. 1998)
# NH4+ + 1.32 NO2- + ... -> 1.02 N2 + 0.26 NO3- + ...
nh4_in = 50.0
no2_in = 1.32 * nh4_in
no3_out = 0.26 * nh4_in
tn_in = nh4_in + no2_in
tn_out = no3_out
nh4_removal = 100.0 * (nh4_in - 0.0) / nh4_in
tn_removal = 100.0 * (tn_in - tn_out) / tn_in
print("Anammox stoich: NH4 removal = %.1f%%, TN removal = %.1f%%, gap = %.1f points" % (nh4_removal, tn_removal, nh4_removal - tn_removal))
assert nh4_removal - tn_removal > 10.0

print("RESULT: criteria define no baseline, metric (NH4 vs NO2 vs NO3 vs TN), plant model, seed policy, or held-out set; fixed-seed overfit passes while failing generalization.")
