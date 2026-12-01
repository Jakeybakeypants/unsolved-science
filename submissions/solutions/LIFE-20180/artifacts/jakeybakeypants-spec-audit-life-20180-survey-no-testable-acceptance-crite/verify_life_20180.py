import re
import random

spec = {
    'id': 'LIFE-20180',
    'title': 'A Comprehensive Survey of Retrieval-Augmented Large Language Models for Decision Making in Agriculture: Unsolved Problems and Research Opportunities',
    'publication_year': 2025,
    'cited_by_count': 43,
    'statement': 'Peer-reviewed open frontier (2025, 43 citations) in Agricultural Sciences > Crop Science & Agronomy. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/life-20180',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

text = spec['statement'] + ' ' + spec['criteria']

# 1. Quantitative content of the acceptance criteria
nums_criteria = re.findall(r'\d+(?:\.\d+)?', spec['criteria'])
nums_statement = re.findall(r'\d+(?:\.\d+)?', spec['statement'])
meta = {str(spec['publication_year']), str(spec['cited_by_count'])}
acceptance_numbers = [n for n in nums_criteria if n not in meta]
acceptance_numbers += [n for n in nums_statement if n not in meta]
print('numbers in criteria:', nums_criteria)
print('numbers in statement:', nums_statement, '(all bibliographic metadata: year and citation count)')
print('acceptance-relevant numeric thresholds:', len(acceptance_numbers))

# 2. Metric / dataset / task vocabulary
metric_terms = ['accuracy', 'f1', 'bleu', 'rouge', 'threshold', 'dataset', 'benchmark', 'error',
                'p-value', 'exact match', 'recall', 'precision', 'hallucination rate', 'yield',
                'baseline', 'retrieval', 'corpus', 'metric']
found = [t for t in metric_terms if re.search(r'\b' + re.escape(t) + r'\b', text.lower())]
print('metric/dataset/task terms found in statement+criteria:', found)

# 3. Tier / adapter / criteria mismatch
lab_terms = ['assay', 'plant', 'soil', 'field trial', 'greenhouse', 'sample', 'strain', 'cultivar', 'wet-lab']
lab_in_title = [t for t in lab_terms if t in spec['title'].lower()]
soft_terms = ['language model', 'retrieval-augmented', 'survey']
soft_in_title = [t for t in soft_terms if t in spec['title'].lower()]
print('wet-lab terms in title:', lab_in_title, '| software/survey terms in title:', soft_in_title)
lab_optional = bool(re.search(r'lab confirmation or expert review', spec['criteria']))
print('stage 2 is a disjunction (lab OR expert review), so tier3 lab requirement is optional:', lab_optional)
print('tier:', spec['tier'], '| adapter:', spec['adapter'], '| verifier_repo:', spec['verifier_repo'])
pending_verifier = 'pending' in spec['verifier_repo']

# 4. Operationalise the criteria literally. Stage 1 asks for a reproducible
#    script. Stage 2 asks for lab or expert sign-off. Neither refers to a task
#    score, so we can measure how the decision depends on scientific content.
def literal_spec_decision(script_runs_deterministically, reviewer_signs_off, task_score):
    # task_score is accepted but cannot enter: the spec defines no metric or threshold.
    return bool(script_runs_deterministically and reviewer_signs_off)

random.seed(0)
scores = [random.random() for _ in range(1000)]
scores += [0.0] * 50  # degenerate submissions with zero task skill
accepted = [literal_spec_decision(True, True, s) for s in scores]
print('submissions:', len(scores), 'accepted under the literal spec:', sum(accepted),
      '| accepted with task_score == 0:', sum(1 for s, a in zip(scores, accepted) if a and s == 0.0))

# 5. Any added threshold is arbitrary because nothing in the spec identifies one.
for thr in (0.1, 0.3, 0.5, 0.7, 0.9):
    frac = sum(1 for s in scores if s >= thr) / len(scores)
    print('  if a threshold of %.1f were silently assumed, pass rate = %.3f' % (thr, frac))

# 6. Constant-output trivial submission is indistinguishable from a real one
def trivial_submission():
    return 'RAG helps agriculture decision making'
def real_submission():
    return 'a proposed benchmark with retrieval corpus, grounding metric and baselines'
print('trivial and substantive submissions decided identically:',
      literal_spec_decision(True, True, 0.0) == literal_spec_decision(True, True, 1.0))

assert len(acceptance_numbers) == 0
assert not found
assert not lab_in_title and lab_optional and pending_verifier
assert all(accepted)
print('PROOF: no measurable acceptance criterion; the verdict is independent of task content; the lab tier is vacuous for a survey.')
