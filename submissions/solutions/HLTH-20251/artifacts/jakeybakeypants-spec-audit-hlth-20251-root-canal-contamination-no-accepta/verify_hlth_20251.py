import math
import random

# Pure-stdlib repro (no numpy/scipy needed).
# Audit target: HLTH-20251 (root canal molecular-analysis contamination controls)
# tier3_hybrid_lab / protocol_peer_review / criteria =
# 'Two-stage validation: reproducible in-silico / analytical screening followed by
#  experimental lab confirmation or expert review.'


def pois_cdf(k, lam):
    """P(N <= k) for N ~ Poisson(lam), computed in log space."""
    total = 0.0
    for i in range(k + 1):
        total += math.exp(-lam + i * math.log(lam) - math.lgamma(i + 1))
    return min(total, 1.0)


def pois_sf_ge(k, lam):
    """P(N >= k)."""
    return 1.0 - pois_cdf(k - 1, lam)


print("=== A. The stated criteria contain no checkable predicate ===")


def literal_spec_verifier(payload):
    # The only mechanical reading of the criteria text: both stages are present.
    # No LOD, no NTC count, no reagent-only blank rule, no acceptance threshold,
    # no reviewer count/agreement rule, verifier_repo is 'pending'.
    return bool(payload.get("stage1_screening")) and bool(payload.get("stage2_confirmation"))


payloads = {
    "rigorous (3 NTC, extraction blanks, LOD defined)": {
        "stage1_screening": "3 NTC + 3 extraction blanks, LOD=10 copies",
        "stage2_confirmation": "independent lab"},
    "sloppy (1 NTC, no blanks, no LOD)": {
        "stage1_screening": "1 NTC",
        "stage2_confirmation": "one reviewer said ok"},
    "vacuous (no controls at all)": {
        "stage1_screening": "screened",
        "stage2_confirmation": "reviewed"},
}
results = {k: literal_spec_verifier(v) for k, v in payloads.items()}
for k, v in results.items():
    print(f"  accepted={v}  <- {k}")
assert all(results.values())
print("  => protocols of wildly different contamination-control quality are indistinguishable.")

print()
print("=== B. Single-NTC 'negative control' is trivially gameable (retry/cherry-pick) ===")
# Reagent (kit-ome) contaminant DNA in low-biomass reaction: Poisson with mean lam_c copies.
lam_c = 3.0
p_clean = math.exp(-lam_c)  # P(NTC has zero copies)
print(f"  contaminant mean per reaction = {lam_c} copies; P(single NTC shows 0 copies) = {p_clean:.4f}")
for k in (1, 5, 10, 20, 50):
    p_any = 1.0 - (1.0 - p_clean) ** k
    print(f"  contaminated workflow, {k:>2} unreported NTC attempts -> P(at least one 'clean' NTC) = {p_any:.3f}")
assert 1.0 - (1.0 - p_clean) ** 20 > 0.6
# independent Monte Carlo check, seed-independent conclusion (several seeds)


def poisson_draw(rng, lam):
    L = math.exp(-lam)
    k, p = 0, 1.0
    while True:
        p *= rng.random()
        if p <= L:
            return k
        k += 1


for seed in (1, 2, 3):
    rng = random.Random(seed)
    trials = 4000
    hits = 0
    for _ in range(trials):
        if any(poisson_draw(rng, lam_c) == 0 for _ in range(20)):
            hits += 1
    print(f"  MC seed={seed}: fraction of contaminated workflows with a 'clean' NTC in 20 tries = {hits / trials:.3f}")
    assert hits / trials > 0.5

print()
print("=== C. Unspecified, asymmetric detection thresholds let a contaminant-only canal pass as 'infected' ===")
# Truly sterile canal: sample signal = reagent contaminant only, mean 300 copies.
lam = 300.0
T_ntc = 1000      # NTC called positive only at >= 1000 copies (lenient, not forbidden by spec)
T_sample = 100    # sample called positive at >= 100 copies
p_ntc_flagged = pois_sf_ge(T_ntc, lam)
p_sample_pos = pois_sf_ge(T_sample, lam)
print(f"  P(NTC flagged contaminated)           = {p_ntc_flagged:.3e}")
print(f"  P(sterile sample reported 'positive') = {p_sample_pos:.6f}")
assert p_ntc_flagged < 1e-6 and p_sample_pos > 0.999999
print("  => controls 'pass' and a bacteria-free canal is reported infected with ~100% probability.")

print()
print("=== D. Contaminant fraction in low-biomass signal (not constrained by criteria) ===")
for true_copies in (30, 300, 3000, 30000):
    frac = lam / (lam + true_copies)
    print(f"  true target {true_copies:>6} copies, contaminant {lam:.0f} -> contaminant share of signal = {frac:.3f}")
assert lam / (lam + 30) > 0.9

print()
print("CONCLUSION: the spec fixes no LOD, NTC replicate number, blank types, shared thresholds,")
print("or reviewer rule, and has no executable verifier, so a pass/fail on 'contamination control'")
print("is not identifiable; the demonstrated exploits satisfy the literal criteria text.")
