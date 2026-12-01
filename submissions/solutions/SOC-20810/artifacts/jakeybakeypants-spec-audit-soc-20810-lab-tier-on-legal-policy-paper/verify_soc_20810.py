import hashlib
import json
import random

SPEC = {
    "id": "SOC-20810",
    "title": "Slu\u017ebeni\u010dki odnosi u lokalnoj i podru\u010dnoj (regionalnoj) samoupravi u Hrvatskoj \u2013 regulacija i otvorena pitanja",
    "domain": "Social Sciences",
    "subfield": "Public Administration & Policy",
    "statement": "Peer-reviewed open frontier (2018, 0 citations) in Political Science \u203a Public Administration & Policy. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "tier": "tier3_hybrid_lab",
    "adapter": "protocol_peer_review",
    "verifier_repo": "verifiers/pending/soc-20810",
    "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
}


def toks(s):
    out = []
    for w in s.lower().replace("(", " ").replace(")", " ").replace(",", " ").replace("\u2013", " ").replace("\u203a", " ").split():
        w = w.strip(".:;")
        if w:
            out.append(w)
    return out


print("=== Check 1: statement carries no problem content from the title ===")
t, s = set(toks(SPEC["title"])), set(toks(SPEC["statement"]))
print("title tokens:", sorted(t))
print("overlap title/statement:", sorted(t & s))
non_ascii = sum(1 for c in SPEC["title"] if ord(c) > 127)
print("non-ASCII chars in title (Croatian text, English statement):", non_ascii)
assert len(t & s) == 0

print("\n=== Check 2: criteria contain no problem-specific term ===")
specific = ["croatia", "hrvatsk", "local", "regional", "civil", "servant", "official",
            "employment", "law", "statute", "municipal", "county", "metric", "threshold"]
blob = (SPEC["criteria"] + " " + SPEC["statement"]).lower()
found = [w for w in specific if w in blob]
print("problem-specific / quantitative terms found:", found)
assert found == []

print("\n=== Check 3: tier/domain mismatch ===")
lab_required = "lab" in SPEC["tier"] and "experimental lab confirmation" in SPEC["criteria"]
lab_observable_possible = SPEC["domain"] not in ("Social Sciences",)
print("tier demands lab stage:", lab_required, "| lab observable exists for domain:", lab_observable_possible)
print("verifier_repo is a pending stub:", "pending" in SPEC["verifier_repo"])
assert lab_required and not lab_observable_possible

print("\n=== Check 4: operationalising the criteria gives an accept-anything gate ===")
# Stage 1: 'reproducible screening' -> the only checkable property is determinism across reruns.
# Stage 2: 'lab confirmation OR expert review' -> a disjunction. No rubric, reviewer count,
# threshold or ground truth is defined, so the unspecified 'expert review' branch always applies.


def stage1_reproducible(submission_fn):
    return submission_fn(seed=1) == submission_fn(seed=1)


def stage2(lab_confirmed, expert_review_passed):
    return lab_confirmed or expert_review_passed


def null_submission(seed):
    # Content-free: hashes the title and asserts nothing about Croatian civil-service law.
    return hashlib.sha256(SPEC["title"].encode()).hexdigest()


def wrong_claim_submission(seed):
    # Deterministic but substantively arbitrary claim.
    return json.dumps({"claim": "Croatian local civil servants are governed by no statute"})


def random_submission(seed):
    return random.random()  # ignores seed, so non-reproducible


rows = []
for name, fn in [("null_hash", null_submission),
                 ("false_claim", wrong_claim_submission),
                 ("random_noise", random_submission)]:
    rows.append((name, stage1_reproducible(fn), stage2(False, True)))
    print(f"{name:13s} stage1_pass={rows[-1][1]} stage2_pass(expert branch)={rows[-1][2]}")

# The null and the substantively false claim are indistinguishable by the spec: both pass.
assert rows[0][1] and rows[1][1] and rows[0][2] and rows[1][2]
# The only discriminator is determinism, which is unrelated to scientific correctness.
assert not rows[2][1]
print("\nRESULT: spec gives identical verdicts for a content-free submission and a false claim;")
print("the only rejected input is a non-deterministic one. Lab stage is inapplicable to a legal/")
print("policy paper, and no verifier exists (pending stub). Loophole confirmed.")
