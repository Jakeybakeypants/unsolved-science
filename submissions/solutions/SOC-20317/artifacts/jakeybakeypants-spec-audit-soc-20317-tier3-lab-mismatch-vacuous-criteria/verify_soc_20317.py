import hashlib
import random

SPEC = {
    "id": "SOC-20317",
    "title": "Sustainable Entrepreneurship in Response to Grand Challenges: What Do We Know and How Do We Move Forward?",
    "domain": "Social Sciences",
    "statement": "Peer-reviewed open frontier (2019, 19 citations) in Business & Management \u203a Entrepreneurship & Innovation. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "tier": "tier3_hybrid_lab",
    "adapter": "protocol_peer_review",
    "verifier_repo": "verifiers/pending/soc-20317",
    "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
    "compute_runs_on": "contributor_local",
}

PUNCT = "".join(chr(c) for c in range(33, 127) if not chr(c).isalnum())
TABLE = str.maketrans({ch: " " for ch in PUNCT})


def words(text):
    return set(text.lower().translate(TABLE).split())


crit = SPEC["criteria"]
cw = words(crit)

# ---- Check 1: criteria contain no quantitative acceptance condition ----
digits = sum(ch.isdigit() for ch in crit)
metric_vocab = {"threshold", "error", "accuracy", "tolerance", "pvalue", "score",
                "metric", "rmse", "auc", "bound", "effect", "alpha", "confidence",
                "sample", "dataset", "estimand", "rubric", "reviewers", "quorum"}
found_metrics = sorted(cw & metric_vocab)
print("digits in criteria:", digits)
print("metric/rubric/estimand words in criteria:", found_metrics)
assert digits == 0
assert found_metrics == []

# ---- Check 2: wet-lab stage is inapplicable to this social-science problem ----
lab_vocab = {"assay", "cell", "cells", "mouse", "reagent", "vitro", "vivo", "wet", "tissue", "protein"}
title_lab = sorted(words(SPEC["title"]) & lab_vocab)
print("domain:", SPEC["domain"], "| tier:", SPEC["tier"], "| lab terms in title:", title_lab)
assert SPEC["domain"] == "Social Sciences" and "lab" in SPEC["tier"] and title_lab == []

# ---- Check 3: statement states no problem derived from the title ----
title_content = words(SPEC["title"]) & {"sustainable", "grand", "challenges", "response", "move", "forward", "know"}
stmt_words = words(SPEC["statement"])
overlap = sorted(title_content & stmt_words)
print("title content words reused in statement:", overlap)
assert overlap == [] and "?" not in SPEC["statement"]

# ---- Check 4: verifier is pending and runs on contributor machine ----
print("verifier_repo:", SPEC["verifier_repo"], "| compute:", SPEC["compute_runs_on"])
assert "pending" in SPEC["verifier_repo"] and SPEC["compute_runs_on"] == "contributor_local"


# ---- Check 5: a literal implementation of the criteria accepts anything ----
def literal_verifier(sub):
    claim = str(sub.get("claim", ""))
    # Stage 1: 'reproducible in-silico / analytical screening' -> deterministic re-run.
    h1 = hashlib.sha256(claim.encode()).hexdigest()
    h2 = hashlib.sha256(claim.encode()).hexdigest()
    stage1 = (h1 == h2)
    # Stage 2: 'experimental lab confirmation OR expert review' -> self-reported flag,
    # no reviewer identity, count, rubric, or pass condition is specified.
    stage2 = bool(sub.get("lab_confirmation") is True or sub.get("expert_review") is True)
    return stage1 and stage2


rng = random.Random(0)
alphabet = "abcdefghijklmnopqrstuvwxyz "
noise = ["".join(rng.choice(alphabet) for _ in range(40)) for _ in range(1000)]
pass_noise = sum(literal_verifier({"claim": s, "expert_review": True}) for s in noise)
print(f"random-noise claims accepted: {pass_noise}/1000")
assert pass_noise == 1000

A = "Sustainable entrepreneurship raises venture survival under grand challenges."
B = "Sustainable entrepreneurship lowers venture survival under grand challenges."
ra = literal_verifier({"claim": A, "expert_review": True})
rb = literal_verifier({"claim": B, "expert_review": True})
print("claim accepted:", ra, "| contradictory claim accepted:", rb)
assert ra and rb

no_flag = literal_verifier({"claim": A})
print("same claim without self-reported flag accepted:", no_flag)
assert no_flag is False
print("RESULT: the only discriminating input is a self-reported boolean; content is never checked.")
