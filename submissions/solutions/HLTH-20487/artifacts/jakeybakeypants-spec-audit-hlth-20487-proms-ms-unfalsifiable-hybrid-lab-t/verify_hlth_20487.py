import math
import random

# Verification text exactly as published in the HLTH-20487 catalog entry.
TITLE = ("The agenda of the global patient reported outcomes for multiple sclerosis "
         "(PROMS) initiative: Progresses and open questions")
CRITERIA = ("Two-stage validation: reproducible in-silico / analytical screening followed by "
            "experimental lab confirmation or expert review.")
TIER = "tier3_hybrid_lab"
ADAPTER = "protocol_peer_review"

print("=== Check 1: criteria contain no problem-specific, measurable acceptance terms ===")
terms = ["multiple sclerosis", "patient reported", "patient-reported", "proms", "edss",
         "psychometric", "validity", "reliab", "minimal clinically important", "mcid",
         "threshold", "endpoint", "sample size", "cohort", "instrument", "effect size",
         "p-value", "alpha", "pre-regist", "multiplicity"]
low = CRITERIA.lower()
hits = [t for t in terms if t in low]
print("title:", TITLE)
print("tier/adapter:", TIER, "/", ADAPTER)
print("problem-specific or quantitative terms found in criteria:", hits, "count =", len(hits))
assert len(hits) == 0

print()
print("=== Check 2: stage 2 is a disjunction, so 'lab confirmation' is optional ===")
stage1, stage2 = CRITERIA.split(" followed by ")
alts = [a.strip(" .") for a in stage2.split(" or ")]
print("stage 2 alternatives:", alts)
non_experimental = [a for a in alts if "lab" not in a]
print("alternatives that need no experiment:", non_experimental)
assert len(alts) == 2 and len(non_experimental) == 1
print("=> 'tier3_hybrid_lab' can be satisfied by subjective expert review alone;")
print("   a PROM-agenda paper has no wet-lab step to confirm at all.")

print()
print("=== Check 3: stage 1 'screening' has no pre-specified endpoint, so null data can 'pass' ===")
# Stage 1 does not fix an outcome measure, a statistic, a threshold or multiplicity control.
# A submitter can therefore compute K candidate PROM-domain vs clinical-outcome associations
# on pure noise and report the best one.
random.seed(20487)
N = 50        # simulated patients
K = 20        # candidate PROM domains / clinical outcomes (analyst's freedom)
SIMS = 600

def corr(x, y):
    n = len(x)
    mx = sum(x) / n
    my = sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    return sxy / math.sqrt(sxx * syy)

def pval(r, n):
    # Fisher z approximation, two-sided
    z = math.atanh(r) * math.sqrt(n - 3)
    return math.erfc(abs(z) / math.sqrt(2))

fixed_hits = 0      # a single pre-registered endpoint
best_hits_05 = 0    # best of K endpoints, p < 0.05
best_hits_01 = 0    # best of K endpoints, p < 0.01
for _ in range(SIMS):
    outcome = [random.gauss(0, 1) for _ in range(N)]   # pure noise
    ps = []
    for _k in range(K):
        domain = [random.gauss(0, 1) for _ in range(N)]  # pure noise
        ps.append(pval(corr(domain, outcome), N))
    if ps[0] < 0.05:
        fixed_hits += 1
    m = min(ps)
    if m < 0.05:
        best_hits_05 += 1
    if m < 0.01:
        best_hits_01 += 1

f_fixed = fixed_hits / SIMS
f_best05 = best_hits_05 / SIMS
f_best01 = best_hits_01 / SIMS
print(f"null data, single pre-specified endpoint: false-positive rate at 0.05 = {f_fixed:.3f}")
print(f"null data, best of {K} unconstrained endpoints: P(min p < 0.05) = {f_best05:.3f} (theory {1 - 0.95 ** K:.3f})")
print(f"null data, best of {K} unconstrained endpoints: P(min p < 0.01) = {f_best01:.3f} (theory {1 - 0.99 ** K:.3f})")
assert f_best05 > 0.5 and f_fixed < 0.12
print()
print("RESULT: criteria are generic, contain no testable acceptance rule, allow expert review in place of any")
print("experiment, and stage-1 screening can be passed on pure noise by endpoint cherry-picking.")
