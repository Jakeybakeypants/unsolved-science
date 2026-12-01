import json
import random

SPEC = {
    "id": "SOC-20284",
    "title": "A Grand Challenges-Based Research Agenda for Scholarly Communication and Information Science",
    "domain": "Social Sciences",
    "field": "Library & Information Science",
    "statement": "Peer-reviewed open frontier (2018, 28 citations) in Library & Information Science > Libraries, Archives & Information Services. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "verification": {
        "tier": "tier3_hybrid_lab",
        "adapter": "protocol_peer_review",
        "verifier_repo": "verifiers/pending/soc-20284",
        "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
        "compute_runs_on": "contributor_local",
    },
}

crit = SPEC["verification"]["criteria"].lower()
stmt = SPEC["statement"].lower()

# ---- Check 1: static properties of the spec ----
digits_in_criteria = sum(ch.isdigit() for ch in crit)
quant_words = [w for w in ("threshold", "error", "tolerance", "p-value", "metric", "score",
                           "accuracy", "seed", "dataset", "rubric", "reviewers", "quorum")
               if w in crit]
print("numeric tokens in criteria:", digits_in_criteria)
print("metric/threshold/rubric/seed/dataset/quorum words in criteria:", quant_words)
print("statement poses a concrete question (contains '?' or 'prove/find/show/determine'):",
      any(k in stmt for k in ("?", "prove", "find ", "show ", "determine")))
print("verifier_repo is pending placeholder:", "pending" in SPEC["verification"]["verifier_repo"])
lab_tier_on_nonlab_domain = ("lab" in SPEC["verification"]["tier"]
                             and SPEC["domain"] == "Social Sciences"
                             and "Information Science" in SPEC["field"])
print("wet/experimental-lab tier assigned to a library-science research agenda:", lab_tier_on_nonlab_domain)

# ---- Check 2: literal-reading verifier (only thing the criteria define) ----
# Stage 1: 'reproducible in-silico / analytical screening' -> no input format, data,
#          seed or metric is specified, so the only checkable thing is a claim flag.
# Stage 2: 'experimental lab confirmation OR expert review' -> a single reviewer OK suffices.
def literal_verifier(payload):
    stage1 = bool(payload.get("claims_reproducible_screening"))
    stage2 = bool(payload.get("lab_confirmation")) or bool(payload.get("expert_review_ok"))
    return stage1 and stage2

rng = random.Random(0)
vocab = ["lorem", "ipsum", "scholarly", "communication", "agenda", "grand", "challenge",
         "open", "access", "metadata", "synergy", "paradigm"]
N = 2000
passes_garbage = 0
for _ in range(N):
    junk = " ".join(rng.choice(vocab) for _ in range(rng.randint(0, 30)))
    payload = {
        "answer": junk,  # content is never inspected: random word salad, possibly empty
        "claims_reproducible_screening": True,
        "lab_confirmation": False,   # no lab exists or is possible for this topic
        "expert_review_ok": True,    # one friendly reviewer
    }
    passes_garbage += literal_verifier(payload)
print(f"random word-salad payloads accepted: {passes_garbage}/{N}")

# Content-independence: acceptance is identical for contradictory/opposite answers
a = literal_verifier({"answer": "Open access ALWAYS raises citations", "claims_reproducible_screening": True, "expert_review_ok": True})
b = literal_verifier({"answer": "Open access NEVER raises citations", "claims_reproducible_screening": True, "expert_review_ok": True})
print("contradictory answers both accepted:", a and b)

# The lab branch is vacuous: a lab-free submission and a lab-confirmed one are indistinguishable
no_lab = literal_verifier({"claims_reproducible_screening": True, "lab_confirmation": False, "expert_review_ok": True})
with_lab = literal_verifier({"claims_reproducible_screening": True, "lab_confirmation": True, "expert_review_ok": False})
print("tier3 'lab' stage bypassed by OR-with-expert-review:", no_lab and with_lab)

# Empty reproducibility object still passes when only the flag is set
print("empty submission w/ flags accepted:", literal_verifier({"claims_reproducible_screening": True, "expert_review_ok": True}))

assert digits_in_criteria == 0 and not quant_words
assert passes_garbage == N and a and b and no_lab and with_lab
print("PROOF: criteria define no measurable acceptance rule; literal verifier accepts 100% of content-free payloads.")
