import itertools
import math

spec = {
    "id": "SOC-20411",
    "title": "The power of a stewardship mind: Reorienting organizations around the duty to care to better address grand challenges",
    "domain": "Social Sciences",
    "field": "Business & Management",
    "statement": "Peer-reviewed open frontier (2025, 7 citations) in Business & Management > Organizational Behavior & Human Resources. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "tier": "tier3_hybrid_lab",
    "adapter": "protocol_peer_review",
    "verifier_repo": "verifiers/pending/soc-20411",
    "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
}

print("=== Check 1: statement contains no problem content ===")
stop = {"the", "of", "a", "to", "better", "around", "power", "address", "organizations", "reorienting"}
title_words = [w.strip(":,.").lower() for w in spec["title"].split()]
content = sorted({w for w in title_words if w not in stop})
stmt = spec["statement"].lower()
hits = [w for w in content if w in stmt]
print("title content words:", content)
print("title content words present in statement:", hits)
assert len(hits) == 0

print("\n=== Check 2: criteria has no operational observable/threshold ===")
crit = spec["criteria"]
num_digits = sum(ch.isdigit() for ch in crit)
print("digits in criteria text:", num_digits)
assert num_digits == 0
print("stage-2 is a disjunction ('lab confirmation' OR 'expert review'):",
      "experimental lab confirmation or expert review" in crit)
print("domain has no wet-lab observable:", spec["domain"], "/", spec["field"],
      "-> but tier =", spec["tier"])
print("verifier_repo is a pending placeholder:", "pending" in spec["verifier_repo"])

print("\n=== Check 3: peer-review verdict depends on unspecified rules ===")
# (a) acceptance rule undefined: same votes, different verdicts
n = 5
rules = {
    "any": lambda k, n: k >= 1,
    "majority": lambda k, n: k > n / 2,
    "two_thirds": lambda k, n: k >= math.ceil(2 * n / 3),
    "unanimous": lambda k, n: k == n,
}
disagree = 0
total = 0
for votes in itertools.product([0, 1], repeat=n):
    k = sum(votes)
    verdicts = {r: f(k, n) for r, f in rules.items()}
    total += 1
    if len(set(verdicts.values())) > 1:
        disagree += 1
print(f"5-reviewer vote patterns where admissible rules disagree: {disagree}/{total} ({100*disagree/total:.1f}%)")
assert disagree > 0

# (b) reviewer selection undefined: fixed pool of 9 (5 accept, 4 reject)
pool = [1] * 5 + [0] * 4
panels = list(itertools.combinations(range(9), 3))
all_acc = sum(1 for p in panels if all(pool[i] for i in p))
all_rej = sum(1 for p in panels if not any(pool[i] for i in p))
print(f"3-reviewer panels from the SAME 9 reviews: {len(panels)}")
print(f"  unanimous ACCEPT panels: {all_acc}, unanimous REJECT panels: {all_rej}")
print(f"  verdict is panel-selection-determined in {all_acc+all_rej}/{len(panels)} panels")
assert all_acc > 0 and all_rej > 0

print("\nCONCLUSION: SOC-20411 is a catalog template with no concrete problem, no observable, "
      "no acceptance quorum, no reviewer-selection rule, and a lab-confirmation tier that "
      "cannot apply to the domain. Outcome is not determined by the spec.")
