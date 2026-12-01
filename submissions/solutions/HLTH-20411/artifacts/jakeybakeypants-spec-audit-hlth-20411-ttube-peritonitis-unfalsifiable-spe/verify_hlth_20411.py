import math
import random
from functools import lru_cache

# Pure stdlib: no numpy needed.

SPEC = {
    "id": "HLTH-20411",
    "title": "Risk Factors of Biliary Peritonitis following T-Tube RemovalThe Unsolved Problem",
    "statement": ("Peer-reviewed open frontier (2019, 0 citations) in Medicine & Clinical Sciences > "
                  "Gastroenterology & Hepatology. Ready for anti-loophole formalization, benchmarking, "
                  "or verifiable breakthroughs."),
    "tier": "tier3_hybrid_lab",
    "adapter": "protocol_peer_review",
    "verifier_repo": "verifiers/pending/hlth-20411",
    "criteria": ("Two-stage validation: reproducible in-silico / analytical screening followed by "
                 "experimental lab confirmation or expert review."),
}

print("=== Part 1: static analysis of the spec text ===")
text = (SPEC["statement"] + " " + SPEC["criteria"]).lower()
required_terms = ["odds ratio", "p-value", "alpha", "multiple", "cohort", "sample size", "endpoint",
                  "definition", "confidence interval", "pre-regist", "false discovery", "bonferroni",
                  "held-out", "validation cohort", "threshold", "incidence"]
missing = [t for t in required_terms if t not in text]
print("digits anywhere in statement+criteria:", any(c.isdigit() for c in SPEC["statement"] + SPEC["criteria"].replace("Two-stage", "")))
print("required quantitative/statistical terms missing: %d of %d" % (len(missing), len(required_terms)))
print("title has fused words ('RemovalThe'):", "RemovalThe" in SPEC["title"])
print("statement names the peritonitis outcome or any risk factor:",
      any(w in text for w in ["peritonitis", "t-tube", "risk factor", "bile"]))
print("verifier_repo is a pending placeholder:", "pending" in SPEC["verifier_repo"])
print("tier requires a wet-lab stage, but the topic is a retrospective clinical association question")
assert len(missing) == len(required_terms)

print()
print("=== Part 2: pure-noise 'risk factor' screening passes an unconstrained criterion ===")
# Hypothetical retrospective cohort: N patients, E with biliary peritonitis after T-tube removal.
# F candidate binary factors, all generated independently of the outcome (true effect = 0).
N, E, P, F, T = 200, 6, 0.3, 20, 2000


@lru_cache(maxsize=None)
def fisher_two_sided(a, k):
    lo = max(0, k - (N - E))
    hi = min(E, k)
    denom = math.comb(N, k)

    def pmf(x):
        return math.comb(E, x) * math.comb(N - E, k - x) / denom

    obs = pmf(a)
    return min(1.0, sum(pmf(x) for x in range(lo, hi + 1) if pmf(x) <= obs * (1 + 1e-9)))


def cum_binom(n, p):
    out, c = [], 0.0
    for i in range(n + 1):
        c += math.comb(n, i) * p ** i * (1 - p) ** (n - i)
        out.append(c)
    out[-1] = 1.0
    return out


random.seed(20411)
cumA = cum_binom(E, P)
cumB = cum_binom(N - E, P)
A_vals = random.choices(range(E + 1), cum_weights=cumA, k=T * F)
B_vals = random.choices(range(N - E + 1), cum_weights=cumB, k=T * F)

hits_uncorrected = 0
hits_bonf = 0
single_hits = 0
for t in range(T):
    ps = []
    for f in range(F):
        a = A_vals[t * F + f]
        b = B_vals[t * F + f]
        ps.append(fisher_two_sided(a, a + b))
    m = min(ps)
    if m < 0.05:
        hits_uncorrected += 1
    if m < 0.05 / F:
        hits_bonf += 1
    if ps[0] < 0.05:
        single_hits += 1

fwer = hits_uncorrected / T
print("null studies: %d, candidate factors each: %d, events per cohort: %d of %d" % (T, F, E, N))
print("single pre-specified factor false-positive rate: %.3f" % (single_hits / T))
print("'at least one significant risk factor' rate on PURE NOISE (uncorrected): %.3f" % fwer)
print("same, with Bonferroni threshold alpha/F: %.3f" % (hits_bonf / T))
print("=> a noise-only submission yields a 'significant risk factor' in about %.0f%% of cohorts" % (100 * fwer))
print("   and the spec gives no rule (alpha, correction, pre-registration, validation cohort) to reject it.")
assert fwer > 0.15
assert hits_bonf / T < 0.06
assert fwer > 3 * (hits_bonf / T)

print()
print("=== Part 3: seed / cohort shopping ===")
# An author can regenerate or resample the cohort until a chosen factor looks significant;
# nothing in the criteria forbids this or fixes a data source.
found = None
for seed in range(1, 2000):
    r = random.Random(seed)
    a = r.choices(range(E + 1), cum_weights=cumA, k=1)[0]
    b = r.choices(range(N - E + 1), cum_weights=cumB, k=1)[0]
    if fisher_two_sided(a, a + b) < 0.05:
        found = (seed, a, b, fisher_two_sided(a, a + b))
        break
print("first seed giving a 'significant' pre-chosen factor on pure noise: seed=%s, exposed events=%s, exposed non-events=%s, p=%.4f" % found)
assert found is not None and found[3] < 0.05
print("PROOF COMPLETE: spec is under-determined and unfalsifiable as written.")
