import math
import string

SPEC = {
    "id": "SOC-20311",
    "title": "Mavericks and Diplomats: Bridging Commercial and Institutional Entrepreneurship for Society\u2019s Grand Challenges",
    "domain": "Social Sciences",
    "field": "Business & Management",
    "subfield": "Entrepreneurship & Innovation",
    "statement": "Peer-reviewed open frontier (2024, 19 citations) in Business & Management > Entrepreneurship & Innovation. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "tier": "tier3_hybrid_lab",
    "adapter": "protocol_peer_review",
    "verifier_repo": "verifiers/pending/soc-20311",
    "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
}


def words(text):
    table = str.maketrans({c: " " for c in string.punctuation + "\u2019\u2018"})
    return [w for w in text.lower().translate(table).split() if w]


STOP = {"and", "for", "the", "of", "in", "to", "with", "between"}

# ---- Check 1: statement carries no problem-specific content ----
title_content = {w for w in words(SPEC["title"]) if len(w) > 3 and w not in STOP}
stmt_words = set(words(SPEC["statement"]))
overlap = sorted(title_content & stmt_words)
missing = sorted(title_content - stmt_words)
print("title content words:", sorted(title_content))
print("present in statement (only the subfield label):", overlap)
print("title concepts absent from statement:", missing)
frac = len(overlap) / len(title_content)
print("fraction of title concepts in statement: %.2f" % frac)
assert frac <= 0.2

# ---- Check 2: criteria has no acceptance machinery ----
crit = SPEC["criteria"].lower()
machinery = ["quorum", "threshold", "rubric", "reviewers", "minimum", "accept",
             "score", "metric", "baseline", "pass", "majority", "unanimous", "conflict"]
found = [m for m in machinery if m in crit]
numeric_tokens = [w for w in words(crit) if any(ch.isdigit() for ch in w)]
print("acceptance-rule terms found in criteria:", found)
print("numeric tokens in criteria:", numeric_tokens)
assert not found and not numeric_tokens

# ---- Check 3: tier / domain / adapter mismatch ----
# Tier requires a lab stage, but the criteria say 'lab confirmation OR expert review',
# so the lab stage is optional and collapses to expert review. For a conceptual
# management-science paper no wet-lab assay exists at all.
lab_required_by_tier = "lab" in SPEC["tier"]
lab_optional = ("lab confirmation or expert review" in crit)
in_silico_artifact_defined = any(k in crit for k in ["dataset", "simulation", "code", "model spec"])
print("tier demands lab:", lab_required_by_tier, "| criteria make lab optional ('or'):", lab_optional)
print("domain/field:", SPEC["domain"], "/", SPEC["field"],
      "| verifier_repo is pending placeholder:", "pending" in SPEC["verifier_repo"])
print("criteria defines a concrete in-silico artifact:", in_silico_artifact_defined)
assert lab_required_by_tier and lab_optional and not in_silico_artifact_defined
assert SPEC["domain"] == "Social Sciences" and "pending" in SPEC["verifier_repo"]

# ---- Check 4: verdict depends on unspecified aggregation rule ----
# A content-free/null submission; each reviewer approves it with prob p.
# The spec fixes neither n nor the aggregation rule, so acceptance probability
# varies by orders of magnitude depending on the (unstated) rule.
p = 0.2
n = 5
p_any = 1 - (1 - p) ** n
k = n // 2 + 1
p_major = sum(math.comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(k, n + 1))
p_all = p ** n
print("null-submission acceptance, p=%.2f n=%d:" % (p, n))
print("  any-one-approves : %.5f" % p_any)
print("  majority         : %.5f" % p_major)
print("  unanimous        : %.5f" % p_all)
ratio = p_any / p_all
print("  ratio any/unanimous = %.0fx" % ratio)
assert p_any > 0.6 and p_major < 0.07 and ratio > 1000

# Reviewer shopping: the submitter picks the panel (no independence rule), so
# with a panel of n friendly reviewers (p=0.9) acceptance is near-certain even
# under majority rule.
p_f = 0.9
p_major_friendly = sum(math.comb(n, j) * p_f ** j * (1 - p_f) ** (n - j) for j in range(k, n + 1))
print("majority acceptance with self-selected friendly panel (p=0.9): %.5f" % p_major_friendly)
assert p_major_friendly > 0.99

print("RESULT: SOC-20311 spec has no concrete problem, a tier/lab mismatch, and no acceptance rule; verdict is gameable.")
