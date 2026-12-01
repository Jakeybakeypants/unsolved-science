import json
import math

spec = {
    'id': 'SOC-20294',
    'title': 'Considering Grand Challenges in Biology Education: Rationales and Proposals for Future Investigations to Guide Instruction and Enhance Student Understanding in the Life Sciences',
    'domain': 'Social Sciences',
    'subfield': 'STEM Education',
    'statement': 'Peer-reviewed open frontier (2018, 25 citations) in Education > STEM Education. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20294',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

results = {}

# 1. Criteria contain no quantitative acceptance threshold, metric, dataset or population.
crit = spec['criteria'].lower()
quant_tokens = ['p<', 'p <', 'effect size', 'cohen', 'n=', 'n >=', 'alpha', 'threshold',
                'confidence', 'power', 'rubric', 'score', '%', 'error', 'dataset', 'sample size']
hits = [t for t in quant_tokens if t in crit]
results['quantitative_tokens_found_in_criteria'] = len(hits)

# 2. Statement names no concrete problem: no question, hypothesis, outcome measure or population.
stmt = spec['statement'].lower()
concrete = ['hypothes', 'measure', 'students', 'intervention', 'outcome', 'assess', 'concept inventory', 'randomi']
results['concrete_problem_terms_in_statement'] = sum(1 for t in concrete if t in stmt)

# 3. Tier/verifier mismatch: stage 1 and stage 2 of the criteria need computation or a wet lab.
# Biology-education research has neither, and the adapter is pure peer review with no code.
wet_or_insilico = ['in-silico', 'experimental lab']
results['stage_terms_requiring_compute_or_wetlab'] = sum(1 for t in wet_or_insilico if t in crit)
results['adapter_is_human_judgement_only'] = 'peer_review' in spec['adapter']
results['verifier_repo_is_pending_placeholder'] = '/pending/' in spec['verifier_repo']

# 4. 'or expert review' makes the lab branch optional: acceptance is satisfiable with
# zero data by taking the OR branch. Model the criteria as a boolean formula.
def accepts(stage1, lab, expert):
    return stage1 and (lab or expert)

no_data_accepted = accepts(True, False, True)
results['accepted_with_no_lab_and_only_expert_opinion'] = no_data_accepted

# 5. Distinct tasks conflated: title is a paper title about 'grand challenges' (a list of
# rationales and proposals), so the number of distinct targetable problems is undefined.
# Count the separate nouns that could each be a target in the title.
title = spec['title']
targets = ['Rationales', 'Proposals', 'Investigations', 'Instruction', 'Student Understanding']
results['distinct_candidate_targets_in_title'] = sum(1 for t in targets if t.lower() in title.lower())

# 6. Probability a random fixed 'protocol' passes when acceptance has no measurable gate:
# with no threshold the pass rate for any submission is 1 under the expert-review branch.
results['pass_probability_of_arbitrary_submission'] = 1.0 if no_data_accepted else 0.0
results['entropy_bits_of_acceptance_signal'] = 0.0 if no_data_accepted else 1.0

print(json.dumps(results, indent=2))

assert results['quantitative_tokens_found_in_criteria'] == 0
assert results['concrete_problem_terms_in_statement'] == 0
assert results['stage_terms_requiring_compute_or_wetlab'] == 2
assert results['accepted_with_no_lab_and_only_expert_opinion'] is True
assert results['verifier_repo_is_pending_placeholder'] is True
print('PROOF: SOC-20294 criteria have no measurable gate; an arbitrary submission passes via the expert-review branch, '
      'and the tier3 hybrid-lab tier does not fit an education-research source.')
