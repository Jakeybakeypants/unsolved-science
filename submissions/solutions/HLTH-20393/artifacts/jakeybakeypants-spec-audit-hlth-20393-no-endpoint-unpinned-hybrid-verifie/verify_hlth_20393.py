import math
import random

# Stdlib-only demo (no numpy needed).
# HLTH-20393: a review title on ROP reactivation, tier3_hybrid_lab, adapter protocol_peer_review,
# criteria = 'reproducible in-silico / analytical screening followed by experimental lab
# confirmation or expert review'. No endpoint, reactivation definition, effect size, alpha,
# sample size, or pre-registration is pinned, and the verifier repo is 'pending'.

def pval(x1, n1, x2, n2):
    if n1 == 0 or n2 == 0:
        return 1.0
    p = (x1 + x2) / (n1 + n2)
    if p <= 0.0 or p >= 1.0:
        return 1.0
    se = math.sqrt(p * (1 - p) * (1.0 / n1 + 1.0 / n2))
    z = (x1 / n1 - x2 / n2) / se
    return math.erfc(abs(z) / math.sqrt(2.0))

def infant(rng):
    has = rng.random() < 0.30            # any reactivation ever
    t = rng.expovariate(1.0 / 20.0) if has else None   # weeks after regression
    return {"has": has, "t": t, "s": rng.random(),
            "zone1": rng.random() < 0.4, "vegf": rng.random() < 0.5}

# Eight equally defensible readings of 'reactivation' (window / severity / subgroup).
ENDPOINTS = {
    "any<=4wk":      (lambda i: True,       lambda i: i["has"] and i["t"] <= 4),
    "any<=12wk":     (lambda i: True,       lambda i: i["has"] and i["t"] <= 12),
    "any<=26wk":     (lambda i: True,       lambda i: i["has"] and i["t"] <= 26),
    "treat-requir":  (lambda i: True,       lambda i: i["has"] and i["s"] > 0.7),
    "post-antiVEGF": (lambda i: i["vegf"],  lambda i: i["has"]),
    "zone1-only":    (lambda i: i["zone1"], lambda i: i["has"]),
    "late>12wk":     (lambda i: True,       lambda i: i["has"] and i["t"] > 12),
    "sev<=26wk":     (lambda i: True,       lambda i: i["has"] and i["t"] <= 26 and i["s"] > 0.5),
}

def evaluate(arm_a, arm_b):
    out = {}
    for name, (inc, ev) in ENDPOINTS.items():
        a = [i for i in arm_a if inc(i)]
        b = [i for i in arm_b if inc(i)]
        xa = sum(1 for i in a if ev(i))
        xb = sum(1 for i in b if ev(i))
        out[name] = pval(xa, len(a), xb, len(b))
    return out

def verify_as_written(stage1_script_runs, lab_confirmation, expert_review):
    # literal reading of the criteria string: stage1 AND (lab OR expert review)
    return bool(stage1_script_runs and (lab_confirmation or expert_review))

def main():
    rng = random.Random(20393)

    # 1. Incidence of 'reactivation' depends on the unpinned definition.
    cohort = [infant(rng) for _ in range(20000)]
    print("Incidence of 'reactivation' in one identical cohort (n=20000):")
    rates = {}
    for name, (inc, ev) in ENDPOINTS.items():
        sub = [i for i in cohort if inc(i)]
        rates[name] = sum(1 for i in sub if ev(i)) / len(sub)
        print("  %-14s %.4f" % (name, rates[name]))
    allrates = [rates[k] for k in ("any<=4wk", "any<=12wk", "any<=26wk", "treat-requir")]
    ratio = max(allrates) / min(allrates)
    print("max/min incidence ratio across all-infant definitions: %.2f" % ratio)
    assert ratio > 3.0

    # 2. A truly NULL intervention 'passes' stage 1 when endpoint is chosen post hoc.
    trials, n = 800, 120
    hits_best = 0
    hits_fixed = 0
    for _ in range(trials):
        a = [infant(rng) for _ in range(n)]
        b = [infant(rng) for _ in range(n)]   # same distribution => zero true effect
        p = evaluate(a, b)
        if min(p.values()) < 0.05:
            hits_best += 1
        if p["any<=26wk"] < 0.05:
            hits_fixed += 1
    fp_best = hits_best / trials
    fp_fixed = hits_fixed / trials
    print("Null-effect false-positive rate, one pre-pinned endpoint: %.3f" % fp_fixed)
    print("Null-effect false-positive rate, best of 8 unpinned endpoints: %.3f" % fp_best)
    print("Inflation factor vs nominal 0.05: %.2fx" % (fp_best / 0.05))
    assert fp_best > 0.08 and fp_best > 1.5 * fp_fixed

    # 3. Stage 2 'lab confirmation OR expert review' is satisfiable with no lab work,
    #    and stage 1 is satisfied by a script that computes nothing.
    empty_script_runs = True
    print("Empty script, no lab, self-asserted expert review passes:",
          verify_as_written(empty_script_runs, False, True))
    assert verify_as_written(empty_script_runs, False, True)

    # 4. Fixed-seed overfitting: scan seeds until a null comparison shows p<0.05 on the target endpoint.
    found = None
    for seed in range(1, 200):
        r = random.Random(seed)
        a = [infant(r) for _ in range(n)]
        b = [infant(r) for _ in range(n)]
        if evaluate(a, b)["any<=26wk"] < 0.05:
            found = seed
            break
    print("First seed giving a 'significant' null result on a single endpoint:", found)
    assert found is not None

    print("CONCLUSION: no pinned endpoint/alpha/n/pre-registration; machine stage is gameable and the OR-clause lets a self-asserted review replace lab confirmation.")

main()
