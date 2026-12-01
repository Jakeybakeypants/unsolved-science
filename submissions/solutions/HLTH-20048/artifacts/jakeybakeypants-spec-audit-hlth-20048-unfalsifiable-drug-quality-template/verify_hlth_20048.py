import random
import math

# Pure-stdlib demonstration (no numpy/scipy needed).
# Audit target: HLTH-20048, tier3_hybrid_lab / protocol_peer_review.

CRITERIA = ("Two-stage validation: reproducible in-silico / analytical screening "
            "followed by experimental lab confirmation or expert review.")
STATEMENT = ("Peer-reviewed open frontier (2011, 112 citations) in Medicine & Clinical "
             "Sciences > Infectious Disease. Ready for anti-loophole formalization, "
             "benchmarking, or verifiable breakthroughs.")

# ---- Part 1: the written spec has no quantitative acceptance content ----
n_digits = sum(ch.isdigit() for ch in CRITERIA)
print("Digits (any numeric threshold) in verification.criteria:", n_digits)
print("Mentions of sensitivity/specificity/LOD/sample size/prevalence in criteria+statement:",
      sum(k in (CRITERIA + STATEMENT).lower()
          for k in ("sensitiv", "specific", "limit of detection", "sample size", "prevalence")))

def spec_gate(stage1_pass, lab_confirmed, expert_review):
    # Literal reading of the criteria: stage1 AND (lab OR expert review)
    return stage1_pass and (lab_confirmed or expert_review)

print("Gate passes with NO lab work, only an expert-review sign-off:",
      spec_gate(True, False, True))

# ---- Part 2: a synthetic country of drug samples ----
rng = random.Random(20048)
N = 200000
# categories: 0 good, 1 substandard API, 2 falsified (no API), 3 API ok but dissolution failure
URBAN_CUTS = (0.93, 0.95, 0.96, 1.00)
RURAL_CUTS = (0.80, 0.87, 0.92, 1.00)

def draw(urban):
    r = rng.random()
    cuts = URBAN_CUTS if urban else RURAL_CUTS
    for i, c in enumerate(cuts):
        if r < c:
            return i
    return 3

urban_flags = [rng.random() < 0.30 for _ in range(N)]
cats = [draw(u) for u in urban_flags]
poor = [c != 0 for c in cats]
truth = sum(poor) / N
print("\nTrue national poor-quality prevalence: %.4f" % truth)

def metrics(flagger):
    tp = fp = tn = fn = 0
    for c in cats:
        f = flagger(c)
        p = c != 0
        if f and p: tp += 1
        elif f and not p: fp += 1
        elif (not f) and p: fn += 1
        else: tn += 1
    acc = (tp + tn) / N
    sens = tp / (tp + fn) if (tp + fn) else float("nan")
    spec = tn / (tn + fp) if (tn + fp) else float("nan")
    return acc, sens, spec

acc0, sens0, spec0 = metrics(lambda c: False)
print("Detector 'always pass' (detects nothing): accuracy=%.3f sensitivity=%.3f specificity=%.3f"
      % (acc0, sens0, spec0))
acc1, sens1, spec1 = metrics(lambda c: c in (1, 2))
print("Detector 'API-content-only' (perfect assay): accuracy=%.3f sensitivity=%.3f specificity=%.3f"
      % (acc1, sens1, spec1))
print("-> 'high-throughput detection' success is undefined: accuracy rewards a null detector"
      " and an API-only assay misses dissolution failures (distinct 'poor quality' observable).")

# ---- Part 3: 'countrywide sampling' is unconstrained ----
urban_idx = [i for i, u in enumerate(urban_flags) if u]
all_idx = list(range(N))

def coverage(pool, n, trials):
    cover = 0
    est_sum = 0.0
    half_sum = 0.0
    for _ in range(trials):
        s = rng.sample(pool, n)
        p = sum(poor[i] for i in s) / n
        h = 1.96 * math.sqrt(max(p * (1 - p), 1e-12) / n)
        est_sum += p
        half_sum += h
        if p - h <= truth <= p + h:
            cover += 1
    return cover / trials, est_sum / trials, half_sum / trials

cov_u, est_u, h_u = coverage(urban_idx, 300, 400)
cov_r, est_r, h_r = coverage(all_idx, 300, 400)
cov_s, est_s, h_s = coverage(all_idx, 30, 400)
print("\nConvenience (urban-only) n=300: mean est=%.3f, 95%% CI coverage of truth=%.3f" % (est_u, cov_u))
print("Random national n=300:          mean est=%.3f, 95%% CI coverage of truth=%.3f, half-width=%.3f" % (est_r, cov_r, h_r))
print("Random national n=30:           mean est=%.3f, half-width=%.3f (uninformative)" % (est_s, h_s))
print("Both urban-only and random sampling are 'countrywide sampling' under the spec.")

assert n_digits == 0
assert spec_gate(True, False, True)
assert acc0 > 0.80 and sens0 == 0.0
assert acc1 > 0.90 and sens1 < 0.70
assert cov_u < 0.05 and cov_r > 0.90
assert h_s > 0.10
print("\nPROOF COMPLETE: the criteria contain no thresholds, an expert-review-only pass path, "
      "and no sampling or detection metric definitions, so biased or null submissions satisfy them.")
