import json
import math

problem = {
    "id": "SOC-20489",
    "title": "Looking through a glass, darkly: the unsolved problem of Brazilian democracy",
    "domain": "Social Sciences",
    "field": "Communication & Media Studies",
    "subfield": "Political Communication",
    "statement": "Peer-reviewed open frontier (2017, 8 citations) in Communication & Media Studies \u203a Political Communication. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "verification": {
        "tier": "tier3_hybrid_lab",
        "adapter": "protocol_peer_review",
        "verifier_repo": "verifiers/pending/soc-20489",
        "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
    },
}

stmt = problem["statement"]
crit = problem["verification"]["criteria"].lower()
title = problem["title"].lower()

# Check 1: statement contains no concrete question, quantity, hypothesis or target
concrete_markers = ["prove", "determine", "estimate", "hypothesis", "whether", "show that",
                    "measure", "compute", "threshold", "%", "p <", "dataset", "variable",
                    "index", "model", "?"]
found = [m for m in concrete_markers if m in stmt.lower()]
print("concrete markers found in statement:", found)

# Check 2: fraction of statement tokens that are catalog boilerplate
words = stmt.replace("(", " ").replace(")", " ").replace(",", " ").split()
boiler = {"peer-reviewed", "open", "frontier", "citations", "in", "ready", "for",
          "anti-loophole", "formalization", "benchmarking", "or", "verifiable",
          "breakthroughs.", "2017", "8", "\u203a"}
topic = {"communication", "&", "media", "studies", "political"}
boiler_n = sum(1 for w in words if w.lower() in boiler)
topic_n = sum(1 for w in words if w.lower() in topic)
print("statement tokens:", len(words), "boilerplate:", boiler_n, "subfield labels:", topic_n,
      "problem-specific:", len(words) - boiler_n - topic_n)

# Check 3: statement never references the title's subject (Brazil / democracy)
subject_hits = [k for k in ["brazil", "democra"] if k in stmt.lower()]
print("title subject terms (brazil, democra) in statement:", subject_hits)

# Check 4: criteria are generic; mention in-silico and lab, none apply to a political-communication essay
print("criteria demand 'in-silico':", "in-silico" in crit, "| 'experimental lab':", "experimental lab" in crit)
print("criteria mention any acceptance threshold or metric:",
      any(k in crit for k in ["threshold", "error", "p-value", "accuracy", "%", "rubric", "score"]))

# Check 5: tier/adapter mismatch
tier = problem["verification"]["tier"]
adapter = problem["verification"]["adapter"]
print("tier:", tier, "adapter:", adapter)
print("tier3 says hybrid lab but adapter is peer review with no machine check:",
      tier == "tier3_hybrid_lab" and adapter == "protocol_peer_review")

# Check 6: reward-hacking: any payload passes since no verifier exists and no rubric
# Simulate: score of arbitrary submissions under a verifier-less spec is constant
def score(payload):
    # the only specified acceptance rule is 'expert review' with no rubric -> unconstrained
    return 1.0

subs = ["", "lorem ipsum", "Brazil is a democracy", "Brazil is not a democracy"]
scores = [score(s) for s in subs]
print("scores for contradictory/empty payloads:", scores)
print("score variance:", sum((s - sum(scores) / len(scores)) ** 2 for s in scores) / len(scores))

assert not found
assert not subject_hits
assert len(set(scores)) == 1
assert math.isclose(sum(scores) / len(scores), 1.0)
print("RESULT: spec has no concrete target, no rubric, and a lab tier for a qualitative political-communication topic; verification is non-discriminating.")
