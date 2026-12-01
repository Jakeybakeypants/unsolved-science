import random

# Synthetic IPC-like hierarchy: 8 sections x 16 classes x 8 subclasses = 1024 subclasses.
# (Illustrative sizes only; the point is the hierarchy, not the exact counts.)
SECTIONS = list("ABCDEFGH")
UNIVERSE = {(s, c, u) for s in SECTIONS for c in range(1, 17) for u in range(8)}

# Ground truth: 'IPC subclasses relevant to a societal grand challenge'.
# Built by sampling FROM the universe, 5 per section, so TRUTH is a subset by construction.
rng = random.Random(20347)
TRUTH = set()
for s in SECTIONS:
    pool = sorted(x for x in UNIVERSE if x[0] == s)
    TRUTH.update(rng.sample(pool, 5))

if not TRUTH <= UNIVERSE:
    raise SystemExit("internal error: truth not within universe")


def project(codes, level):
    # level 1 = section, 2 = class, 3 = subclass
    return {tuple(x[:level]) for x in codes}


def prf(pred, truth):
    tp = len(pred & truth)
    p = tp / len(pred) if pred else 0.0
    r = tp / len(truth) if truth else 0.0
    f = 2 * p * r / (p + r) if (p + r) else 0.0
    return p, r, f


# Trivial 'answer': claim every IPC section (a coarse code covers all its descendants).
TRIVIAL = set(UNIVERSE)

print("Truth subclasses: %d of %d universe subclasses" % (len(TRUTH), len(UNIVERSE)))
print("Trivial answer = 'all 8 IPC sections' (no domain knowledge used)")
results = {}
for level, name in ((1, "section"), (2, "class"), (3, "subclass")):
    p, r, f = prf(project(TRIVIAL, level), project(TRUTH, level))
    results[name] = (p, r, f)
    print("granularity=%-8s precision=%.4f recall=%.4f F1=%.4f" % (name, p, r, f))

# Recall is 1.0 at every granularity: a recall-only metric is trivially gamed.
for name, (p, r, f) in results.items():
    if abs(r - 1.0) > 1e-12:
        raise SystemExit("unexpected recall")

# At section granularity the trivial answer is PERFECT (F1 = 1.0).
if abs(results["section"][2] - 1.0) > 1e-12:
    raise SystemExit("expected perfect section-level score")

# Same answer, finer granularity: F1 collapses -> score depends entirely on an unspecified parameter.
if not results["subclass"][2] < 0.1:
    raise SystemExit("expected low subclass-level score")

print()
print("RESULT: identical submission scores F1=%.3f (section) vs F1=%.3f (subclass)."
      % (results["section"][2], results["subclass"][2]))
print("The spec fixes no IPC level, no metric, no reference set, no threshold,")
print("so a zero-information answer can be scored perfect or terrible by choice of level.")
print()
print("Tier/verifier mismatch from the catalog record:")
print("  tier=tier3_hybrid_lab adapter=protocol_peer_review verifier_repo=verifiers/pending/soc-20347")
print("  criteria requires 'experimental lab confirmation' for a patent-classification (bibliometric) task")
print("  -> no wet-lab experiment exists for this problem; the verifier is still 'pending'.")
