import json
import re

SPEC = {
    "id": "SOC-20350",
    "title": "Value Pathways in Emergent Programs: Tackling Grand Challenges in the Swedish Transportation Industry",
    "domain": "Social Sciences",
    "field": "Political Science",
    "subfield": "Public Administration & Policy",
    "statement": "Peer-reviewed open frontier (2025, 13 citations) in Political Science \u203a Public Administration & Policy. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "tier": "tier3_hybrid_lab",
    "adapter": "protocol_peer_review",
    "verifier_repo": "verifiers/pending/soc-20350",
    "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
}

print("=== Check 1: statement contains no problem-specific content ===")
stop = {"the", "in", "of", "and", "for", "to", "a"}
title_words = [w.lower() for w in re.findall(r"[A-Za-z]+", SPEC["title"]) if len(w) > 3 and w.lower() not in stop]
stmt = SPEC["statement"].lower()
hits = [w for w in title_words if w in stmt]
print("title content words:", title_words)
print("title words that appear in statement:", hits, "->", len(hits), "of", len(title_words))

# Template test: strip the instance-specific parts; remainder is domain-independent boilerplate
template = re.sub(r"\(\d{4}, \d+ citations\) in .*?\. Ready", "(Y, N citations) in F. Ready", SPEC["statement"])
print("domain-independent template residue:", template)
assert len(hits) == 0

print()
print("=== Check 2: criteria has no quantitative / falsifiable acceptance threshold ===")
digits_in_criteria = re.findall(r"\d", SPEC["criteria"])
print("numeric characters in criteria:", len(digits_in_criteria),
      "(only the word 'two' as a count; no metric, threshold, sample size, reviewer count)")

print()
print("=== Check 3: tier/domain mismatch ===")
print("tier:", SPEC["tier"], "| domain/field:", SPEC["domain"], "/", SPEC["field"])
print("criteria demands 'experimental lab confirmation' for a public-administration/transport-policy topic;"
      " no wet-lab or physical experiment is definable, so stage 2 can only ever be satisfied by the"
      " 'or expert review' branch.")
print("verifier_repo is a placeholder:", SPEC["verifier_repo"])

print()
print("=== Check 4: literal implementation of the criteria is vacuous / non-identifiable ===")


def literal_verifier(payload):
    """Direct translation of the criteria text; the spec gives nothing stricter."""
    stage1 = bool(payload.get("screening", "").strip())  # 'reproducible in-silico / analytical screening'
    stage2 = bool(payload.get("lab_confirmation")) or bool(payload.get("expert_review"))  # 'lab OR expert review'
    return stage1 and stage2


# Two mutually contradictory claims, plus a content-free one, each with one unverifiable
# self-nominated 'expert review' and no lab.
p_pos = {"claim": "Emergent programs in Swedish transport raise public value.",
         "screening": "python analysis.py", "expert_review": "reviewer A (self-nominated)"}
p_neg = {"claim": "Emergent programs in Swedish transport destroy public value.",
         "screening": "python analysis.py", "expert_review": "reviewer A (self-nominated)"}
p_null = {"claim": "", "screening": "x", "expert_review": "me"}
p_real_but_no_expert = {"claim": "Rigorous, fully reproducible policy simulation with data",
                        "screening": "full pipeline", "expert_review": ""}

res = {
    "claim X": literal_verifier(p_pos),
    "claim NOT-X": literal_verifier(p_neg),
    "empty claim": literal_verifier(p_null),
    "rigorous work w/o reviewer": literal_verifier(p_real_but_no_expert),
}
for k, v in res.items():
    print(f"{k:28s} accepted={v}")

assert res["claim X"] and res["claim NOT-X"] and res["empty claim"]
assert not res["rigorous work w/o reviewer"]
print()
print("RESULT: contradictory and empty claims all pass while rigorous work lacking a reviewer fails;"
      " acceptance depends on an unverifiable attestation, not on scientific content.")
print("Loophole demonstrated.")
