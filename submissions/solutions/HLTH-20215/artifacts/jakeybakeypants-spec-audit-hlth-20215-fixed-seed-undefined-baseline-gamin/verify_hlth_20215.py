import random
import math

# HLTH-20215: lupus nephritis serum/urine biomarkers.
# Criteria: 'Reproducible simulation or fixed-seed benchmark container objectively
# beating the public baseline.' No dataset, generator, metric, baseline value,
# held-out protocol or seed policy is defined, and the contributor runs the
# container locally (compute_runs_on = contributor_local).
# Demonstration: a candidate 'biomarker' that is pure noise (true AUC = 0.5)
# beats a baseline once the contributor picks the seed.

N_POS = 20
N_NEG = 20
BASELINE_AUC = 0.70   # stand-in for the unspecified 'public baseline'
TARGET = 0.80


def auc_from_scores(scores, labels):
    order = sorted(range(len(scores)), key=lambda i: scores[i])
    rank_sum_pos = 0.0
    for r, i in enumerate(order, start=1):
        if labels[i] == 1:
            rank_sum_pos += r
    n_pos = sum(labels)
    n_neg = len(labels) - n_pos
    u = rank_sum_pos - n_pos * (n_pos + 1) / 2.0
    return u / (n_pos * n_neg)


LABELS = [1] * N_POS + [0] * N_NEG   # active LN vs inactive


def run_container(seed):
    # The candidate marker is pure noise: it carries NO information about labels.
    rng = random.Random(seed)
    scores = [rng.gauss(0.0, 1.0) for _ in LABELS]
    return auc_from_scores(scores, LABELS)


# 1) Attacker scans seeds until the null marker 'beats' the baseline.
found_seed = None
found_auc = None
for s in range(200000):
    a = run_container(s)
    if a >= TARGET:
        found_seed, found_auc = s, a
        break

print("Baseline AUC (unspecified in spec, assumed): %.2f" % BASELINE_AUC)
print("Pure-noise candidate, fixed seed %s -> AUC = %.3f (beats baseline: %s)" % (
    found_seed, found_auc, found_auc > BASELINE_AUC))

# 2) Same container on fresh seeds shows there is no real signal.
fresh = [run_container(10**6 + k) for k in range(3000)]
mean_auc = sum(fresh) / len(fresh)
frac_beat = sum(1 for a in fresh if a > BASELINE_AUC) / len(fresh)
sd = math.sqrt(sum((a - mean_auc) ** 2 for a in fresh) / (len(fresh) - 1))
print("Fresh seeds (n=3000): mean AUC = %.3f, sd = %.3f, fraction beating baseline = %.3f" % (
    mean_auc, sd, frac_beat))

# 3) Baseline ambiguity: the verdict flips with the choice of 'public baseline'.
for b in (0.60, 0.70, 0.80, 0.90):
    print("If baseline AUC = %.2f, fixed-seed verdict 'beats baseline' = %s" % (b, found_auc > b))

assert found_seed is not None and found_auc > BASELINE_AUC
assert abs(mean_auc - 0.5) < 0.02
print("PROOF: a zero-information marker 'objectively beats the baseline' under the stated")
print("criteria via seed selection, while its true expected AUC is ~0.5.")
