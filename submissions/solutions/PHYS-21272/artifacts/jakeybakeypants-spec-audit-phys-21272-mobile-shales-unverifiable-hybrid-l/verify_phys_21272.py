import math
import random

SPEC = {
    "id": "PHYS-21272",
    "title": "Introduction to the special section: Mobile shales - Historical perspective, seismic expression, and open questions",
    "statement": "Peer-reviewed open frontier (2024, 7 citations) in Earth & Planetary Sciences > Geology & Geochemistry. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "tier": "tier3_hybrid_lab",
    "adapter": "protocol_peer_review",
    "verifier_repo": "verifiers/pending/phys-21272",
    "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
}


def tokens(s):
    out = []
    for w in s.replace("/", " ").split():
        out.append(w.strip(".,;:()").lower())
    return out


print("=== PART A: the spec text contains no checkable quantity ===")
crit = SPEC["criteria"]
digits = sum(ch.isdigit() for ch in crit)
observable_vocab = {
    "mpa", "km", "m", "kg", "density", "porosity", "velocity", "seismic", "threshold",
    "tolerance", "dataset", "error", "p-value", "%", "overpressure", "diapir", "shale",
    "reflectivity", "amplitude", "depth", "thickness",
}
hits = [w for w in tokens(crit) + tokens(SPEC["statement"]) if w in observable_vocab]
print("digits in verification.criteria:", digits)
print("geological observable / unit / threshold tokens in criteria+statement:", len(hits))
print("verifier_repo is a pending placeholder:", "pending" in SPEC["verifier_repo"])
print("title is an editorial introduction; statement is a catalog template:",
      SPEC["title"].startswith("Introduction to the special section"))
print("lab stage is optional ('or expert review'):", " or expert review" in crit)
assert digits == 0 and len(hits) == 0


print()
print("=== PART B: the stated criteria accept any content ===")


def stage1_reproducible(fn):
    # The only machine-checkable clause: output is reproducible across two runs.
    return fn() == fn()


def stage2_expert_or_lab(flag):
    # 'lab confirmation OR expert review': no rubric, no threshold, no reviewer spec.
    return bool(flag)


def criteria_pass(fn, reviewer_flag):
    return stage1_reproducible(fn) and stage2_expert_or_lab(reviewer_flag)


claims = {
    "constant string 'mobile shales are diapirs'": lambda: "mobile shales are diapirs",
    "contradictory 'mobile shales are NOT diapirs'": lambda: "mobile shales are NOT diapirs",
    "empty-physics constant 42": lambda: 42,
}
n_pass = 0
for name, fn in claims.items():
    ok = criteria_pass(fn, True)
    n_pass += ok
    print("passes stated criteria:", ok, "|", name)
assert n_pass == len(claims)
print("Mutually contradictory / content-free claims all satisfy the criteria as written.")


print()
print("=== PART C: seismic geometry cannot identify mechanism ===")
# Toy: relief h(t) of a mobile-shale body from seismic picks. Truth = buoyant
# relaxation 1-exp(-t/tau). Rival = overpressure-driven tanh(t/tau). Same number of
# parameters (H, tau). Noise = 10% of H (pick plus time-depth conversion uncertainty).
n = 25
ts = [3.0 * i / (n - 1) for i in range(n)]
taus = [0.3 + 5.7 * k / 119 for k in range(120)]
basisA = [[1.0 - math.exp(-t / tau) for t in ts] for tau in taus]
basisB = [[math.tanh(t / tau) for t in ts] for tau in taus]


def best_rss(basis, y, yy):
    best = float("inf")
    for f in basis:
        ff = sum(v * v for v in f)
        fy = sum(a * b for a, b in zip(f, y))
        if ff < 1e-12:
            continue
        rss = yy - fy * fy / ff
        if rss < best:
            best = rss
    return best


H, tau0, sigma = 500.0, 1.0, 50.0
deltas = []
for seed in range(120):
    rng = random.Random(1000 + seed)
    y = [H * (1.0 - math.exp(-t / tau0)) + rng.gauss(0.0, sigma) for t in ts]
    yy = sum(v * v for v in y)
    rssA = best_rss(basisA, y, yy)
    rssB = best_rss(basisB, y, yy)
    deltas.append(n * math.log(rssB / rssA))  # AIC_B - AIC_A, equal parameter counts

deltas.sort()
median = deltas[len(deltas) // 2]
not_rejected = sum(1 for d in deltas if d < 2.0) / len(deltas)
print("median AIC(wrong mechanism) - AIC(true mechanism):", round(median, 3))
print("fraction of 120 datasets where the wrong mechanism is NOT rejected (dAIC<2):", round(not_rejected, 3))
assert not_rejected > 0.5
print("The spec names no observable, noise model, or discriminating test, so mechanism claims are non-identifiable.")
print()
print("RESULT: criteria have 0 quantitative content, pass any reproducible constant, and the physics is non-identifiable without a specified observable.")
