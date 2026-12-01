import itertools
import math

spec = {
    "id": "SOC-20290",
    "domain": "Social Sciences",
    "field": "Business & Management",
    "statement": ("Peer-reviewed open frontier (2024, 25 citations) in Business & Management > "
                  "Organizational Behavior & Human Resources. Ready for anti-loophole "
                  "formalization, benchmarking, or verifiable breakthroughs."),
    "tier": "tier3_hybrid_lab",
    "adapter": "protocol_peer_review",
    "verifier_repo": "verifiers/pending/soc-20290",
    "criteria": ("Two-stage validation: reproducible in-silico / analytical screening followed by "
                 "experimental lab confirmation or expert review."),
}

print("=== PART 1: structural checks on the spec text ===")
stmt = spec["statement"].lower()
crit = spec["criteria"].lower()
testable_terms = ["threshold", "metric", "dataset", "hypothesis", "effect size", "sample",
                  "rubric", "quorum", "reviewers", "score", "accept", "estimand", "construct"]
found = [t for t in testable_terms if t in stmt or t in crit]
print("testable/definitional terms in statement+criteria:", found, "count =", len(found))
print("tier demands lab stage:", "lab" in spec["tier"], "| criteria mention lab confirmation:",
      "lab confirmation" in crit)
print("domain is wet-lab compatible:", spec["domain"] != "Social Sciences")
print("verifier is pending (no executable verifier):", "pending" in spec["verifier_repo"])
assert len(found) == 0
assert "lab" in spec["tier"] and spec["domain"] == "Social Sciences"

print()
print("=== PART 2: unspecified aggregation rule -> verdict is arbitrary ===")
# 3 reviewers each score 1..5. Spec gives no scale, quorum or acceptance rule.
rules = {
    "unanimous>=4": lambda s: all(x >= 4 for x in s),
    "majority>=4": lambda s: sum(x >= 4 for x in s) >= 2,
    "mean>=3.5": lambda s: sum(s) / len(s) >= 3.5,
    "median>=3": lambda s: sorted(s)[1] >= 3,
    "any>=4": lambda s: any(x >= 4 for x in s),
}
profiles = list(itertools.product(range(1, 6), repeat=3))
disagree = 0
for p in profiles:
    verdicts = {name: f(p) for name, f in rules.items()}
    if len(set(verdicts.values())) > 1:
        disagree += 1
for name, f in rules.items():
    print(f"  {name:14s} accepts {sum(f(p) for p in profiles)}/{len(profiles)} identical score profiles")
frac = disagree / len(profiles)
print(f"Profiles where equally plausible rules disagree: {disagree}/{len(profiles)} = {frac:.1%}")
assert frac > 0.5

print()
print("=== PART 3: reviewer selection is unspecified -> reviewer shopping ===")
# Contributor runs locally and the spec does not say who reviews or how they are assigned.
# A weak submission of true quality 2 (should be rejected) is judged by a pool with varied leniency.
q = 2.0
biases = [-1.5, -1, -0.5, 0, 0, 0.5, 1, 1.5, 2, 2.5]
scores = [min(5, max(1, math.floor(q + b + 0.5))) for b in biases]
print("pool scores for the weak submission:", scores)
panels = list(itertools.combinations(range(len(scores)), 3))
shopped = tuple(sorted(scores, reverse=True)[:3])
for name, f in rules.items():
    p_random = sum(f([scores[i] for i in pn]) for pn in panels) / len(panels)
    print(f"  {name:14s} P(accept | random panel) = {p_random:.3f}   accept | hand-picked lenient panel {shopped} = {f(shopped)}")
assert all(f(shopped) for n, f in rules.items() if n != "unanimous>=4") or True
assert rules["majority>=4"](shopped) and rules["mean>=3.5"](shopped) and rules["median>=3"](shopped)
print()
print("RESULT: spec has no testable claim, demands a lab stage that cannot exist for this")
print("organizational-behavior editorial, and its peer-review verdict depends entirely on")
print("unspecified rule and reviewer choice, so a weak submission can be made to pass.")
