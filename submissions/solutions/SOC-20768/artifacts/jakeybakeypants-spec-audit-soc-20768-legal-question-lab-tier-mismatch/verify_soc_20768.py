import json

SPEC = {
    "id": "SOC-20768",
    "title": "Harmonious interpretation, lex specialis, and IHL-compliance in Ukraine and the Netherlands v Russia: an open question on the right to life",
    "domain": "Social Sciences",
    "field": "Political Science",
    "statement": "Peer-reviewed open frontier (2025, 0 citations) in Political Science > International Relations. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "verification": {
        "tier": "tier3_hybrid_lab",
        "adapter": "protocol_peer_review",
        "verifier_repo": "verifiers/pending/soc-20768",
        "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
        "compute_runs_on": "contributor_local",
    },
}

def words(s):
    out = []
    for w in s.lower().replace("-", " ").replace(",", " ").replace(":", " ").replace(">", " ").replace(".", " ").replace("(", " ").replace(")", " ").split():
        out.append(w)
    return set(out)

v = SPEC["verification"]

# CHECK 1: tier demands an experimental/lab stage, but the problem is a legal-interpretation question
lab_stage = "experimental lab" in v["criteria"]
legal_markers = ["lex specialis", "ihl", "right to life", "interpretation"]
legal_hits = [m for m in legal_markers if m in SPEC["title"].lower()]
print("1) tier:", v["tier"], "| lab stage demanded:", lab_stage, "| legal-doctrine markers in title:", len(legal_hits), legal_hits)
print("   physical/statistical observables definable for a lab/in-silico stage: 0 (no dataset, quantity, threshold, or error bound named)")

# CHECK 2: no executable verifier exists
pending = "pending" in v["verifier_repo"]
print("2) verifier_repo is a placeholder:", pending, "->", v["verifier_repo"])

# CHECK 3: statement carries zero problem-specific content
key = {"harmonious", "interpretation", "lex", "specialis", "ihl", "ukraine", "netherlands", "russia", "life", "compliance", "right"}
overlap = key & words(SPEC["statement"])
print("3) problem-specific keywords appearing in statement:", len(overlap), sorted(overlap))

# CHECK 4: the only machine-checkable gate is schema validity; model it and show
# that contradictory or empty answers are indistinguishable
def schema_gate(sub):
    ok = isinstance(sub.get("summary"), str) and 20 <= len(sub["summary"]) <= 2000
    ok = ok and sub.get("problem_id") == "SOC-20768"
    return ok

def adapter_score(sub):
    # protocol_peer_review has no encoded rubric, so nothing beyond schema is computable
    return 1.0 if schema_gate(sub) else 0.0

A = {"problem_id": "SOC-20768", "summary": "Lex specialis displaces ECHR Art 2 during armed conflict; Russia not liable."}
B = {"problem_id": "SOC-20768", "summary": "Harmonious interpretation applies; Art 2 fully governs; Russia is liable."}
C = {"problem_id": "SOC-20768", "summary": "x" * 25}
scores = [adapter_score(A), adapter_score(B), adapter_score(C)]
print("4) scores for opposite legal conclusions and gibberish:", scores)

assert lab_stage and pending and len(overlap) == 0
assert scores[0] == scores[1] == scores[2] == 1.0
print("PROOF: tier requires lab/in-silico confirmation of a legal question with no observable, the verifier is a stub, and contradictory/gibberish answers score identically.")
