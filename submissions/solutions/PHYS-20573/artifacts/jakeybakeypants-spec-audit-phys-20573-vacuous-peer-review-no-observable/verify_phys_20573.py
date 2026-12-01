import re
import random

title = "Controllable synthesis and formation mechanism study of homoleptic alkynyl-protected Au nanoclusters: recent advances, grand challenges, and great opportunities"
statement = "Peer-reviewed open frontier (2021, 27 citations) in Materials Science > Nanomaterials & Nanotechnology. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs."
criteria = "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review."
verification = {"tier": "tier3_hybrid_lab", "adapter": "protocol_peer_review", "verifier_repo": "verifiers/pending/phys-20573", "compute_runs_on": "contributor_local"}


def tok(s):
    return re.findall(r"[a-z0-9]+", s.lower())


st_tok = tok(statement)
cr_tok = tok(criteria)
ti_tok = tok(title)

# 1. Numbers: criteria have none; statement only has bibliometric ones (year, citations)
crit_numbers = [t for t in cr_tok if t.isdigit()]
stmt_numbers = [t for t in st_tok if t.isdigit()]
print("numeric tokens in criteria:", crit_numbers)
print("numeric tokens in statement (bibliometric only):", stmt_numbers)
assert crit_numbers == []
assert stmt_numbers == ["2021", "27"]

# 2. No acceptance observable / threshold vocabulary (exact-token match)
quant_terms = {"threshold", "tolerance", "error", "rmse", "mae", "yield", "efficiency", "nm",
               "atoms", "nuclearity", "cluster", "clusters", "spectrum", "xrd", "mass",
               "kinetics", "rate", "temperature", "concentration", "ratio", "percent",
               "accuracy", "purity", "size", "dispersity", "metric", "score"}
found_quant = sorted(quant_terms & set(st_tok + cr_tok))
print("quantitative/observable terms in statement+criteria:", found_quant)
assert found_quant == []

# 3. No overlap between problem-specific title terms and statement/criteria
title_specific = {"au", "alkynyl", "homoleptic", "nanoclusters", "synthesis", "formation", "mechanism", "protected"}
assert title_specific <= set(ti_tok)
overlap = sorted(title_specific & set(st_tok + cr_tok))
print("title-specific chemistry terms reused in statement/criteria:", overlap)
assert overlap == []

# 4. Literal verifier built from the criteria: stage 1 = 'reproducible' (deterministic rerun),
#    stage 2 = 'lab confirmation OR expert review' with no rubric.
choices = [11, 25, 38, 144]


def screen(seed):
    # a pure random-number 'screening' that predicts a nuclearity: no chemistry at all
    return random.Random(seed).choice(choices)


def literal_verifier(seed, lab_confirmed=False, expert_ok=True):
    stage1 = screen(seed) == screen(seed)  # 'reproducible'
    stage2 = lab_confirmed or expert_ok     # disjunction; expert_ok has no rubric
    return stage1 and stage2


seed_a = next(s for s in range(1000) if screen(s) == 25)
seed_b = next(s for s in range(1000) if screen(s) == 38)
ra, rb = literal_verifier(seed_a), literal_verifier(seed_b)
print(f"seed {seed_a} claims nuclearity {screen(seed_a)} -> accepted={ra}")
print(f"seed {seed_b} claims nuclearity {screen(seed_b)} -> accepted={rb}")
assert ra and rb and screen(seed_a) != screen(seed_b)

# 5. Tier/runtime mismatch: tier requires lab stage but compute is contributor_local, verifier pending
assert "lab" in verification["tier"]
assert verification["compute_runs_on"] == "contributor_local"
assert "pending" in verification["verifier_repo"]
print("tier requires wet-lab stage, but compute_runs_on=contributor_local and verifier_repo is 'pending'")

# 6. Title is a review title, not a problem
review_markers = {"advances", "challenges", "opportunities"}
assert review_markers <= set(ti_tok)
print("title contains review-article markers:", sorted(review_markers))
print("RESULT: spec defines no observable, threshold, or ground truth; contradictory trivial claims both pass.")
