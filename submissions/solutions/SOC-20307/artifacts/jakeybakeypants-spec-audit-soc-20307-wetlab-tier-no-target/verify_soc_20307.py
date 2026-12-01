import json

spec = {
    "id": "SOC-20307",
    "title": "Opportunities to \u201cMake Macro Matter\u201d through the Grand Challenges for Social Work",
    "domain": "Social Sciences",
    "field": "Political Science",
    "subfield": "Public Administration & Policy",
    "statement": "Peer-reviewed open frontier (2021, 20 citations) in Political Science > Public Administration & Policy. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "tier": "tier3_hybrid_lab",
    "adapter": "protocol_peer_review",
    "verifier_repo": "verifiers/pending/soc-20307",
    "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
}

text = (spec["statement"] + " " + spec["criteria"]).lower()

# 1. Tier/domain mismatch: criteria demand experimental lab confirmation or in-silico screening
lab_terms = ["experimental lab", "in-silico", "screening"]
lab_hits = [t for t in lab_terms if t in text]
wet_domains = {"Biology", "Chemistry", "Medicine", "Physics", "Materials Science", "Life Sciences"}
print("domain:", spec["domain"], "| lab-style terms demanded by criteria:", lab_hits)
print("domain could host an experimental lab stage:", spec["domain"] in wet_domains)

# 2. No quantitative acceptance rule anywhere
measurable = ["threshold", "metric", "rubric", "score", "reviewers", "quorum", "tolerance",
              "effect size", "p-value", "sample", "dataset", "baseline", "%"]
measurable_hits = [m for m in measurable if m in text]
print("measurable acceptance terms found:", measurable_hits, "count =", len(measurable_hits))

# 3. No concrete target: statement is only catalog metadata (year, citations, field path)
tokens = [w.strip(".,()>") for w in spec["statement"].split()]
numeric = [w for w in tokens if w.isdigit()]
print("numeric tokens in statement:", numeric, "(year and citation count only, no target)")
print("title/problem named in statement:", "grand challenges" in spec["statement"].lower() or "make macro matter" in spec["statement"].lower())

# 4. Verifier is a placeholder
print("verifier_repo is pending placeholder:", "pending" in spec["verifier_repo"])

# 5. Gaming demo: with no rubric, the accept rule is an unconstrained free parameter.
# The same fixed reviewer score set passes or fails purely by the chosen threshold.
scores = [3, 4, 5, 2, 4]
mean = sum(scores) / len(scores)
verdicts = {th: mean >= th for th in (2.0, 3.0, 3.5, 4.0, 4.5)}
print("fixed reviews mean:", mean, "verdict by unstated threshold:", json.dumps({str(k): v for k, v in verdicts.items()}))
flip = len(set(verdicts.values())) > 1
print("verdict flips with arbitrary threshold:", flip)

assert lab_hits and spec["domain"] not in wet_domains
assert len(measurable_hits) == 0
assert "pending" in spec["verifier_repo"]
assert flip
print("PROOF: tier3 lab stage inapplicable, no concrete target, no acceptance rule, verifier pending.")
