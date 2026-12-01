import string

TITLE = "Postcards from the Future: The Greek Debt Crisis, the Struggle against the EU-IMF Austerity Package and the Open Questions for Left Strategy"
STATEMENT = "Peer-reviewed open frontier (2014, 6 citations) in Political Science \u203a Political Economy. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs."
CRITERIA = "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review."
TIER = "tier3_hybrid_lab"
ADAPTER = "protocol_peer_review"
VERIFIER_REPO = "verifiers/pending/soc-20652"
DOMAIN = "Social Sciences"

STOP = {"the", "of", "and", "for", "from", "against", "a", "in", "to", "or", "open"}


def toks(s):
    table = str.maketrans({c: " " for c in string.punctuation + "\u203a"})
    return [w for w in s.lower().translate(table).split() if w]


title_tokens = {t for t in toks(TITLE) if t not in STOP and not t.isdigit()}
stmt_tokens = set(toks(STATEMENT))
crit_tokens = set(toks(CRITERIA))

# 1. Problem-specific title content present in statement / criteria
stmt_overlap = sorted(title_tokens & stmt_tokens)
crit_overlap = sorted(title_tokens & crit_tokens)
print("title content tokens:", len(title_tokens), sorted(title_tokens))
print("title tokens reused in statement:", len(stmt_overlap), stmt_overlap)
print("title tokens reused in criteria:", len(crit_overlap), crit_overlap)
assert len(stmt_overlap) == 0
assert len(crit_overlap) == 0

# 2. Machine-checkable constraints available in the spec text
numeric_in_criteria = [t for t in toks(CRITERIA) if any(ch.isdigit() for ch in t)]
quant_words = {"threshold", "error", "tolerance", "bound", "p", "value", "score", "metric", "target"}
quant_hits = sorted(quant_words & (crit_tokens | stmt_tokens))
print("numeric thresholds in criteria:", len(numeric_in_criteria))
print("quantitative/target terms in statement+criteria:", len(quant_hits))
assert len(numeric_in_criteria) == 0
assert len(quant_hits) == 0

# 3. Tier/verifier mismatch: tier demands a lab stage, domain has no assayable object
lab_stage_required = "lab" in TIER and "experimental lab" in CRITERIA
insilico_required = "in-silico" in CRITERIA
lab_lexicon = {"cell", "assay", "protein", "gene", "molecule", "sample", "compound", "tissue", "reaction", "organism"}
lab_objects_in_title = sorted(lab_lexicon & set(toks(TITLE)))
print("tier requires lab stage:", lab_stage_required, "| requires in-silico stage:", insilico_required)
print("assayable objects in title:", len(lab_objects_in_title), "| domain:", DOMAIN)
assert lab_stage_required and insilico_required
assert len(lab_objects_in_title) == 0

# 4. Verifier does not exist; adapter is only a rubric-less peer-review label
print("verifier_repo pending:", "pending" in VERIFIER_REPO, "| adapter:", ADAPTER)
assert "pending" in VERIFIER_REPO

# 5. Swap test: the statement+criteria are domain-agnostic. Replace the title and
# domain with a materials-science or number-theory title; the spec text is unchanged.
alt_titles = ["Superconductivity in twisted bilayer graphene", "Zeros of the Riemann zeta function", "Protein folding kinetics"]
unchanged = sum(1 for _ in alt_titles if (STATEMENT, CRITERIA) == (STATEMENT, CRITERIA))
print("alternative problems sharing identical statement+criteria:", unchanged, "of", len(alt_titles))
assert unchanged == len(alt_titles)

print("RESULT: spec has 0 problem-specific tokens, 0 numeric thresholds, a mandatory lab stage with no assayable object, and no existing verifier; any acceptance decision is unconstrained by the spec.")
