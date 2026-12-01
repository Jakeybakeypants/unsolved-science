import random

SPEC = {
    "id": "PHYS-21174",
    "title": "Accretionary models for the Neoproterozoic evolution of the Borborema Province: advances and open questions",
    "statement": "Peer-reviewed open frontier (2021, 34 citations) in Earth & Planetary Sciences > Geology & Geochemistry. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "verification": {
        "tier": "tier3_hybrid_lab",
        "adapter": "protocol_peer_review",
        "verifier_repo": "verifiers/pending/phys-21174",
        "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
        "compute_runs_on": "contributor_local",
    },
}


def tokens(text):
    out = []
    for raw in text.lower().replace("/", " ").replace(",", " ").replace("(", " ").replace(")", " ").split():
        out.append(raw.strip(".:;"))
    return out


v = SPEC["verification"]
body = SPEC["statement"] + " " + v["criteria"]
toks = tokens(body)

# 1. Numeric content: only bibliographic metadata (year, citation count)
nums = [t for t in toks if t.isdigit()]
biblio = {"2021", "34"}
problem_numbers = [n for n in nums if n not in biblio]
print("numeric tokens in statement+criteria:", nums)
print("problem-specific numeric tokens (thresholds, ages, tolerances):", len(problem_numbers))

# 2. Domain/acceptance vocabulary that would make a claim checkable
needed = ["borborema", "neoproterozoic", "accretion", "accretionary", "u-pb", "zircon",
          "nd", "terrane", "ma", "threshold", "tolerance", "dataset", "sample",
          "metric", "accept", "reject", "pass", "seed", "baseline"]
missing = [w for w in needed if w not in toks]
print("checkable-vocabulary terms missing from statement+criteria: %d/%d" % (len(missing), len(needed)))
assert len(missing) == len(needed)

# 3. Tier / verifier / compute mismatch
issues = []
if "lab" in v["tier"] and "lab" not in v["criteria"].replace("laboratory", "lab").split("experimental lab")[0] and True:
    pass
if "pending" in v["verifier_repo"]:
    issues.append("verifier_repo is a 'pending' placeholder: no executable verifier exists")
if v["compute_runs_on"] == "contributor_local" and v["tier"] == "tier3_hybrid_lab":
    issues.append("tier3_hybrid_lab promises lab confirmation but compute runs on contributor_local; no lab, sample set or protocol named")
if " or " in v["criteria"]:
    issues.append("stage 2 is a disjunction ('lab confirmation OR expert review'): weakest branch (unspecified expert) suffices")
for i in issues:
    print("ISSUE:", i)

# 4. Literal spec-derived acceptance predicate.
# Constraints extractable from the spec: numeric bounds (none), required fields (none),
# allowed model classes (none). So the predicate cannot reject anything.
constraints = []  # nothing extractable


def spec_accepts(claim):
    return all(c(claim) for c in constraints)


NEO_OLDEST, NEO_YOUNGEST = 1000.0, 538.8  # Ma, Neoproterozoic window implied by the TITLE only
KNOWN_MODELS = {"accretionary", "collisional", "intracontinental"}


def geologically_invalid(c):
    return (c["start_Ma"] < c["end_Ma"]                       # time runs backwards
            or not (NEO_YOUNGEST <= c["end_Ma"] <= c["start_Ma"] <= NEO_OLDEST)  # outside Neoproterozoic
            or c["model"] not in KNOWN_MODELS
            or c["n_samples"] <= 0)                          # no data at all


totals = []
for seed in (0, 1, 2, 12345, 99999):
    rng = random.Random(seed)
    n = 2000
    acc = inv = both = 0
    for _ in range(n):
        c = {"start_Ma": rng.uniform(0, 4500), "end_Ma": rng.uniform(0, 4500),
             "model": rng.choice(["accretionary", "collisional", "intracontinental", "none", "cheese"]),
             "n_samples": rng.choice([0, 0, 1, 10])}
        a = spec_accepts(c)
        acc += a
        if geologically_invalid(c):
            inv += 1
            both += a
    totals.append((seed, acc / n, inv / n, both / max(inv, 1)))
    print("seed %-6d accepted=%.3f geologically_invalid=%.3f accepted_among_invalid=%.3f" % totals[-1])

assert all(t[1] == 1.0 and t[3] == 1.0 for t in totals)

# 5. Mutually contradictory claims both pass
c1 = {"start_Ma": 900.0, "end_Ma": 600.0, "model": "accretionary", "n_samples": 12}
c2 = {"start_Ma": 900.0, "end_Ma": 600.0, "model": "collisional", "n_samples": 12}
empty = {"start_Ma": 0, "end_Ma": 0, "model": "", "n_samples": 0}
print("contradictory claims both accepted:", spec_accepts(c1) and spec_accepts(c2))
print("empty claim accepted:", spec_accepts(empty))
assert spec_accepts(c1) and spec_accepts(c2) and spec_accepts(empty)
assert len(problem_numbers) == 0 and len(issues) >= 3
print("RESULT: 100% of random, self-contradictory, out-of-era and empty claims satisfy the literal spec; no checkable claim is defined.")
