import math
import random

# PHYS-21118: LFP/C cathode preparation (tier3_hybrid_lab / protocol_peer_review).
# The spec has no metric, no normalization basis, no C-rate reference, no replicate rule
# and no threshold, so these three exploits are all spec-compliant. Stdlib only.

F = 96485.33
M_LFP = 6.941 + 55.845 + 30.974 + 4 * 15.999
Q_THEORY = F / (3.6 * M_LFP)  # mAh/g, about 169.9
print(f"Theoretical LiFePO4 capacity: {Q_THEORY:.2f} mAh/g")

# Exploit 1: normalization-basis ambiguity (one physical cell, several 'specific capacities')
electrode_mg = 10.0
composite_mg = 0.80 * electrode_mg   # 80 wt% LFP/C composite, 10% carbon black, 10% PVDF
lfp_mg = composite_mg * 0.95         # 5 wt% carbon coating
q_cell_mAh = composite_mg * 163.0 / 1000.0  # honest measurement: 163 mAh/g per composite
bases = {
    "per LFP/C composite": q_cell_mAh / (composite_mg / 1000),
    "per LFP only (carbon coating excluded)": q_cell_mAh / (lfp_mg / 1000),
    "per total electrode (laminate)": q_cell_mAh / (electrode_mg / 1000),
}
for k, v in bases.items():
    print(f"  {k:42s}: {v:7.1f} mAh/g")
vals = list(bases.values())
spread = (max(vals) - min(vals)) / min(vals) * 100
print(f"  spread for the SAME cell: {spread:.1f}%")
lfp_basis = bases["per LFP only (carbon coating excluded)"]
print(f"  LFP-only basis exceeds theoretical capacity: {lfp_basis > Q_THEORY}")
assert spread > 25 and lfp_basis > Q_THEORY

# Exploit 2: C-rate reference capacity unspecified
for ref in (150.0, 160.0, 170.0):
    i_mA = ref * (lfp_mg / 1000)  # 1C current
    print(f"  1C reference {ref:.0f} mAh/g -> current {i_mA:.3f} mA")
ratio = 170.0 / 150.0
print(f"  'same C-rate' currents differ by {100 * (ratio - 1):.1f}%")
assert ratio > 1.13

# Exploit 3: replicate cherry-picking (no n, no statistic, no seed or held-out rule)
TRUE_MEAN, SD, THRESH = 150.0, 4.0, 158.0
trials = 3000
rng = random.Random(0)
honest = cherry = 0
for _ in range(trials):
    cells = [rng.gauss(TRUE_MEAN, SD) for _ in range(30)]
    if sum(cells[:3]) / 3 >= THRESH:
        honest += 1
    if max(cells) >= THRESH:
        cherry += 1
p_h, p_c = honest / trials, cherry / trials
print(f"True mean {TRUE_MEAN} mAh/g, claim threshold {THRESH}")
print(f"  P(pass) honest mean of 3 cells : {p_h:.4f}")
print(f"  P(pass) best-of-30 reporting   : {p_c:.4f}")
assert p_c > 0.3 and p_h < 0.01
print("RESULT: criteria admit non-comparable, gameable claims; no metric, basis, or replicate rule fixed.")
