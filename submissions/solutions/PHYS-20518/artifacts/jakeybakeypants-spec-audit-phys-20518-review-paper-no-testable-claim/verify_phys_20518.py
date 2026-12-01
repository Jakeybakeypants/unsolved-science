import math
import random

# Spec text for PHYS-20518, copied verbatim from the catalog entry.
CRITERIA = ("Two-stage validation: reproducible in-silico / analytical screening "
            "followed by experimental lab confirmation or expert review.")
TITLE = ("Role of nanotechnology in research fields: Medical sciences, military & "
         "tribology- A review on recent advancements, grand challenges and perspectives")
STATEMENT = ("Peer-reviewed open frontier (2023, 47 citations) in Engineering > "
             "Nanotechnology & Microsystems. Ready for anti-loophole formalization, "
             "benchmarking, or verifiable breakthroughs.")

print("=== PART 1: the spec contains no quantitative, checkable content ===")
full = (TITLE + " " + STATEMENT + " " + CRITERIA).lower()
required_terms = ["threshold", "metric", "tolerance", "dataset", "error", "units",
                  "baseline", "seed", "p-value", "sample size", "observable",
                  "material", "coefficient", "efficacy", "wear", "friction"]
missing = [t for t in required_terms if t not in full]
# 'wear'/'friction' can appear only via 'tribology' in the title; check explicitly.
digits_in_criteria = sum(ch.isdigit() for ch in CRITERIA)
print("digits in verification.criteria:", digits_in_criteria)
print("required terms absent from title+statement+criteria:", len(missing), "of", len(required_terms))
print("absent terms:", missing)
assert digits_in_criteria == 0
assert len(missing) >= 12

print()
print("=== PART 2: 'lab confirmation OR expert review' makes the lab stage optional ===")
# Stage 1 is whatever boolean the submitter self-reports (no metric defined).
# Stage 2 = lab OR expert (as literally worded).
def passes(stage1_reported, lab, expert):
    return stage1_reported and (lab or expert)

rows = []
for s1 in (False, True):
    for lab in (False, True):
        for ex in (False, True):
            rows.append((s1, lab, ex, passes(s1, lab, ex)))
no_lab_pass = [r for r in rows if r[3] and not r[1]]
print("truth-table rows that pass with NO experiment performed:", len(no_lab_pass), "of", sum(1 for r in rows if r[3]))
assert len(no_lab_pass) == 1 and no_lab_pass[0] == (True, False, True, True)
print("=> tier3_hybrid_lab is satisfiable with zero lab work (expert-review branch).")

print()
print("=== PART 3: stage-1 'in-silico screening' is passable on pure noise via seed hunting ===")
# Hypothetical 'nano-additive lowers friction coefficient' screening on NULL data.
# There is no specified metric, n, alpha, baseline, or seed policy, so a submitter
# may pick any seed. Both groups below are drawn from the SAME distribution.
def welch_one_sided_p(a, b):
    na, nb = len(a), len(b)
    ma, mb = sum(a) / na, sum(b) / nb
    va = sum((x - ma) ** 2 for x in a) / (na - 1)
    vb = sum((x - mb) ** 2 for x in b) / (nb - 1)
    t = (ma - mb) / math.sqrt(va / na + vb / nb)
    # control minus nano > 0 means 'nano lowers friction'; normal approximation
    return 0.5 * math.erfc(t / math.sqrt(2)), t

N_SEEDS = 2000
n = 30
hits = []
for seed in range(N_SEEDS):
    rng = random.Random(seed)
    control = [rng.gauss(0.5, 0.05) for _ in range(n)]
    nano = [rng.gauss(0.5, 0.05) for _ in range(n)]  # identical null distribution
    p, t = welch_one_sided_p(control, nano)
    if p < 0.01:
        hits.append((seed, p, t))

print("seeds tried:", N_SEEDS, " true effect size: 0")
print("seeds yielding a 'significant' (one-sided p<0.01) friction reduction:", len(hits))
print("first 3 hits (seed, p, t):", [(s, round(p, 5), round(t, 2)) for s, p, t in hits[:3]])
assert len(hits) >= 5
best = min(hits, key=lambda h: h[1])
print("best fabricated screening result: seed=%d p=%.2e" % (best[0], best[1]))

print()
print("=== PART 4: one identical verdict function accepts any of three unrelated 'problems' ===")
claims = ["nano-carrier improves tumour drug delivery (medical)",
          "nano-ceramic coating improves armour ballistic limit (military)",
          "graphene additive lowers wear rate (tribology)"]
verdicts = [passes(True, False, True) for _ in claims]
print(list(zip(claims, verdicts)))
assert all(verdicts)

print()
print("RESULT: spec fixes no observable, threshold, dataset, seed policy or mandatory lab step;"
      " criteria are satisfiable with fabricated stage-1 output plus an expert opinion.")
