import math
import random

# Spec fields copied from the SOC-20067 catalog entry (stdlib only, no numpy).
SPEC = {
    "title": "Penerapan strategi Open Problem Learning melalui pengerjaan Mini Plan Project Management (MPMP) bekerjasama dengan PMIIC",
    "domain": "Social Sciences",
    "field": "Education",
    "subfield": "Curriculum & Instruction",
    "source_type": "openalex_literature",
    "statement": "Peer-reviewed open frontier (2019, 3 citations) in Education > Curriculum & Instruction. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "tier": "tier3_hybrid_lab",
    "adapter": "protocol_peer_review",
    "verifier_repo": "verifiers/pending/soc-20067",
    "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
}

print("=== Part 1: structural checks on the spec ===")

# 1a. Tier/domain mismatch: tier3 demands in-silico + lab stages; Education curriculum has neither.
crit = SPEC["criteria"].lower()
needs_insilico = "in-silico" in crit
needs_lab = "lab" in crit
print("criteria demands in-silico stage:", needs_insilico)
print("criteria demands lab stage      :", needs_lab)
print("field/subfield                  :", SPEC["field"], "/", SPEC["subfield"])
print("source is a classroom pedagogy report (openalex_literature), no simulator, model or assay exists.")
assert needs_insilico and needs_lab

# 1b. The 'or expert review' escape hatch makes stage 2 vacuous.
stage2_has_or = " or expert review" in crit
print("stage 2 satisfiable by 'expert review' alone:", stage2_has_or)
assert stage2_has_or

# 1c. No quantitative acceptance threshold anywhere in criteria.
has_digit = any(ch.isdigit() for ch in SPEC["criteria"])
print("criteria contains any numeric threshold:", has_digit)
assert not has_digit

# 1d. Statement is catalog boilerplate and states no problem; title is the name of a teaching method.
stmt = SPEC["statement"].lower()
concrete_markers = ["measure", "outcome", "hypothesis", "effect", "sample", "score", "rubric", "baseline"]
found = [m for m in concrete_markers if m in stmt or m in crit]
print("concrete-problem markers found in statement/criteria:", found)
assert found == []

# 1e. 'Open Problem Learning' is a pedagogy term; 'open' status is keyword conflation.
print("title contains 'Open Problem' as pedagogy name, status field says 'open':",
      "open problem" in SPEC["title"].lower(), "/ status=open")
assert "open problem" in SPEC["title"].lower()

# 1f. Verifier does not exist yet.
print("verifier_repo is pending placeholder:", "pending" in SPEC["verifier_repo"])
assert "pending" in SPEC["verifier_repo"]

print()
print("=== Part 2: metric gaming because the primary endpoint is unspecified ===")
# A pre/post MPMP classroom study. The spec names no outcome, N, test, or alpha.
# Simulate a TRUE NULL (the strategy does nothing) and let the submitter report any of K outcomes.
random.seed(20067)
N = 30            # students per arm (typical class size)
K = 12            # plausible outcomes: grades, engagement, satisfaction, teamwork, etc.
SIMS = 1500
TCRIT = 2.0017    # two-sided alpha=0.05, df=58

def tstat(a, b):
    ma = sum(a) / len(a)
    mb = sum(b) / len(b)
    va = sum((x - ma) ** 2 for x in a) / (len(a) - 1)
    vb = sum((x - mb) ** 2 for x in b) / (len(b) - 1)
    sp = math.sqrt((va + vb) / 2.0)
    return (ma - mb) / (sp * math.sqrt(2.0 / len(a)))

hit_single = 0
hit_any = 0
for _ in range(SIMS):
    ts = []
    for _k in range(K):
        a = [random.gauss(0, 1) for _i in range(N)]
        b = [random.gauss(0, 1) for _i in range(N)]
        ts.append(abs(tstat(a, b)))
    if ts[0] > TCRIT:
        hit_single += 1
    if max(ts) > TCRIT:
        hit_any += 1

fp_single = hit_single / SIMS
fp_any = hit_any / SIMS
analytic_any = 1 - 0.95 ** K
print(f"null-effect false-positive rate, one pre-declared outcome : {fp_single:.3f} (nominal 0.050)")
print(f"null-effect false-positive rate, best of {K} outcomes      : {fp_any:.3f} (analytic {analytic_any:.3f})")
print(f"inflation factor: {fp_any / max(fp_single, 1e-9):.1f}x")
assert fp_single < 0.09
assert fp_any > 0.35

# Bonferroni-corrected selection restores control, showing a fix is a spec-level change.
random.seed(7)
TCRIT_BONF = 3.2  # approx two-sided alpha=0.05/12 at df=58
hit_b = 0
for _ in range(SIMS):
    m = 0.0
    for _k in range(K):
        a = [random.gauss(0, 1) for _i in range(N)]
        b = [random.gauss(0, 1) for _i in range(N)]
        m = max(m, abs(tstat(a, b)))
    if m > TCRIT_BONF:
        hit_b += 1
print(f"with Bonferroni threshold (spec would need to state it): {hit_b / SIMS:.3f}")
assert hit_b / SIMS < 0.08

print()
print("RESULT: tier3_hybrid_lab / in-silico+lab criteria cannot be applied to an Education")
print("curriculum report; the only reachable path is unconstrained 'expert review' with no")
print("pre-registered endpoint, so a null intervention is 'validated' ~40%+ of the time.")
print("LOOPHOLE CONFIRMED")
