import hashlib
import json

SPEC = {
    "id": "SOC-20555",
    "title": "An Analysis of the Legislative Highlights and the Unsolved Problems of Social Security Law - Taking Basic Endowment Insurance as an Example",
    "domain": "Social Sciences",
    "subfield": "Public Administration & Policy",
    "statement": "Peer-reviewed open frontier (2012, 0 citations) in Political Science > Public Administration & Policy. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "tier": "tier3_hybrid_lab",
    "adapter": "protocol_peer_review",
    "verifier_repo": "verifiers/pending/soc-20555",
    "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
}

def toks(s):
    out = []
    for w in s.lower().replace(">", " ").replace("/", " ").replace(",", " ").replace("-", " ").replace("(", " ").replace(")", " ").replace(".", " ").split():
        w = w.strip(":;")
        if len(w) > 3:
            out.append(w)
    return set(out)

# ---- Check 1: the criteria and statement carry no problem-specific content ----
title_t = toks(SPEC["title"])
crit_t = toks(SPEC["criteria"])
stat_t = toks(SPEC["statement"])
def jac(a, b):
    return len(a & b) / max(1, len(a | b))
print("Jaccard(criteria, title)  =", round(jac(crit_t, title_t), 3))
print("Title-specific terms in statement/criteria:",
      sorted((title_t - toks("an of the and as for in")) & (crit_t | stat_t)))
specific = ["pension", "endowment", "insurance", "security", "legislat", "china", "law", "pooling", "contribution"]
blob = (SPEC["statement"] + " " + SPEC["criteria"]).lower()
print("Domain keywords present in statement+criteria:", [k for k in specific if k in blob])
digits = [c for c in blob if c.isdigit()]
print("Quantitative tokens in criteria (excluding the '2012, 0 citations' catalog metadata):",
      len([c for c in SPEC["criteria"] if c.isdigit()]))

# ---- Check 2: literal formalisation of the stated criteria is satisfied by garbage ----
def stage1_in_silico_screen(payload):
    # 'reproducible in-silico / analytical screening': nothing is specified except reproducibility.
    # Any deterministic function qualifies, so an arbitrary hash of the payload counts.
    def run(p):
        return hashlib.sha256(json.dumps(p, sort_keys=True).encode()).hexdigest()
    return run(payload) == run(payload)

def lab_confirmation_applicable(spec):
    # Wet-lab assays exist for no observable in a legislative/legal-policy analysis.
    lab_domains = {"Life Sciences", "Chemistry", "Physics", "Materials Science", "Medicine"}
    return spec["domain"] in lab_domains

def stage2_expert_review(payload, rubric_fields):
    # No rubric, no reviewer qualification, no threshold in spec: gate has zero parameters.
    return len(rubric_fields) == 0

garbage = {"claim": "Basic endowment insurance has unsolved problems.", "evidence": "none", "noise": 12345}
empty = {}
for name, p in (("garbage", garbage), ("empty", empty)):
    s1 = stage1_in_silico_screen(p)
    lab = lab_confirmation_applicable(SPEC)
    s2_underspecified = stage2_expert_review(p, rubric_fields=[])
    print(f"payload={name:8s} stage1_pass={s1} lab_branch_applicable={lab} "
          f"expert_review_has_no_rubric={s2_underspecified}")

print("verifier_repo is a pending placeholder:", "pending" in SPEC["verifier_repo"])

# ---- Check 3: staleness of the 'open' status (dated post-2012 policy events, public record) ----
events = {
    2018: "central adjustment system for provincial basic pension funds introduced",
    2022: "national unified pooling platform for enterprise-employee basic pension launched",
    2024: "NPC Standing Committee decision on gradual retirement-age increase",
}
print("Policy events after the 2012 paper's publication that may change 'unsolved' status:", len(events))
for y, e in events.items():
    print("  ", y, e)

fail = (jac(crit_t, title_t) == 0.0
        and stage1_in_silico_screen(garbage)
        and not lab_confirmation_applicable(SPEC)
        and stage2_expert_review(garbage, []))
print("SPEC DEFECT CONFIRMED:" , fail)
