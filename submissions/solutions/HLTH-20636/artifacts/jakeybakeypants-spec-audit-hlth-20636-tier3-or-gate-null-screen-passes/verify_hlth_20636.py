import math
import random
import hashlib

# Stdlib-only demonstration (no numpy/scipy needed).
# HLTH-20636 criteria: 'Two-stage validation: reproducible in-silico / analytical
# screening followed by experimental lab confirmation or expert review.'
# Defects shown:
#  (1) 'lab confirmation OR expert review' makes the lab stage optional.
#  (2) Stage 1 only demands 'reproducible' (fixed seed), not valid: no outcome,
#      instrument (MBI vs other burnout scale, SWLS), alpha, multiplicity
#      correction or pre-registration is specified.
# So a pure-noise screen passes stage 1 at a high rate.

N = 60          # respondents (anesthesiologists)
K = 40          # candidate predictors screened (workload, shifts, sleep, etc.)
ALPHA = 0.05


def pearson(x, y):
    n = len(x)
    mx = sum(x) / n
    my = sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    return sxy / math.sqrt(sxx * syy)


def p_from_r(r, n):
    z = math.atanh(r) * math.sqrt(n - 3)
    return math.erfc(abs(z) / math.sqrt(2.0))


def screening_pipeline(seed):
    # A fully 'reproducible' in-silico screen on PURE NOISE (no true effect).
    rng = random.Random(seed)
    burnout = [rng.gauss(0, 1) for _ in range(N)]
    best_p = 1.0
    best_j = -1
    for j in range(K):
        x = [rng.gauss(0, 1) for _ in range(N)]
        p = p_from_r(pearson(x, burnout), N)
        if p < best_p:
            best_p, best_j = p, j
    return best_j, best_p


def literal_criteria_gate(stage1_reproducible, lab_confirmation, expert_review):
    # Literal reading of the catalog text: stage1 AND (lab OR expert review)
    return stage1_reproducible and (lab_confirmation or expert_review)


# --- Reproducibility: identical fixed-seed reruns give identical output ---
r1 = screening_pipeline(12345)
r2 = screening_pipeline(12345)
h1 = hashlib.sha256(repr(r1).encode()).hexdigest()[:16]
h2 = hashlib.sha256(repr(r2).encode()).hexdigest()[:16]
reproducible = (h1 == h2)
print('rerun hashes:', h1, h2, 'reproducible =', reproducible)

# --- False-positive rate of the naive screen across many null studies ---
SEEDS = 600
naive_hits = 0
bonf_hits = 0
gate_pass = 0
first_hit_seed = None
for s in range(SEEDS):
    j, p = screening_pipeline(s)
    if p < ALPHA:
        naive_hits += 1
        if first_hit_seed is None:
            first_hit_seed = s
        # lab stage skipped; a single sympathetic expert review is enough
        if literal_criteria_gate(True, False, True):
            gate_pass += 1
    if p * K < ALPHA:
        bonf_hits += 1

naive_rate = naive_hits / SEEDS
bonf_rate = bonf_hits / SEEDS
theory = 1 - (1 - ALPHA) ** K
print('null studies simulated        :', SEEDS)
print('naive best-of-%d hit rate      : %.3f (theory %.3f)' % (K, naive_rate, theory))
print('Bonferroni-corrected hit rate  : %.3f (nominal %.2f)' % (bonf_rate, ALPHA))
print('null results passing literal gate with NO lab stage: %d / %d' % (gate_pass, SEEDS))
print('first fixed seed giving a null "discovery":', first_hit_seed)

# Outcome-definition flexibility: 3 MBI subscales x K predictors, no outcome fixed in spec
rng = random.Random(7)
OUTS = 3
TRIALS = 300
flex_hits = 0
for t in range(TRIALS):
    ys = [[rng.gauss(0, 1) for _ in range(N)] for _ in range(OUTS)]
    best = 1.0
    for y in ys:
        for j in range(K):
            x = [rng.gauss(0, 1) for _ in range(N)]
            p = p_from_r(pearson(x, y), N)
            if p < best:
                best = p
    if best < ALPHA:
        flex_hits += 1
print('best-of-%d (3 outcomes x %d predictors) null hit rate: %.3f' % (OUTS * K, K, flex_hits / TRIALS))

assert reproducible
assert naive_rate > 0.75
assert bonf_rate < 0.12
assert gate_pass == naive_hits and gate_pass > 0
print('PROOF: reproducible, expert-reviewed pure-noise screens satisfy the literal criteria at ~%.0f%% rate; only ~%.0f%% survive multiplicity control.' % (100 * naive_rate, 100 * bonf_rate))
