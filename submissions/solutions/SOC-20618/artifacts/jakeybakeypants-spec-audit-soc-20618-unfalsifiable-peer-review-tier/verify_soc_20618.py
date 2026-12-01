import json
import math

SPEC = {
    'id': 'SOC-20618',
    'title': 'Psychedelics and autobiographical memory - six open questions',
    'statement': 'Peer-reviewed open frontier (2025, 15 citations) in Psychology > Neuropsychology. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20618',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'bounty': 0,
}

# 1. Concrete-target audit: does the statement name any measurable quantity?
MEASURABLE = ['mg', 'dose', 'effect size', 'cohen', 'p <', 'p<', 'n =', 'threshold',
              'recall', 'score', 'scale', 'auc', 'confidence interval', 'hypothesis',
              'psilocybin', 'lsd', 'questionnaire', 'task']
text = (SPEC['statement'] + ' ' + SPEC['criteria']).lower()
hits = [m for m in MEASURABLE if m in text]
print('measurable tokens found in statement+criteria:', hits, 'count =', len(hits))

# 2. Identifiability: title says six questions, none is stated.
n_questions = 6
questions_stated = 0
print('questions promised =', n_questions, ' questions stated =', questions_stated)

# 3. Tier/adapter/criteria mismatch.
criteria_stages = ['in-silico' in SPEC['criteria'], 'lab confirmation' in SPEC['criteria']]
adapter_is_manual = 'peer_review' in SPEC['adapter']
verifier_pending = 'pending' in SPEC['verifier_repo']
print('criteria promise in-silico stage:', criteria_stages[0])
print('adapter is manual peer review (no executable in-silico check):', adapter_is_manual)
print('verifier repo is pending (no code exists to run):', verifier_pending)

# 4. Acceptance-rule simulation: with the criteria's 'or expert review' branch
# and no pass threshold, every submission is accepted by the lab-OR-review rule.
def accepts(lab_confirmed, expert_review_ok):
    return lab_confirmed or expert_review_ok

grid = [(a, b) for a in (False, True) for b in (False, True)]
accepted = sum(1 for a, b in grid if accepts(a, b))
print('acceptance table (lab, review) ->', [(a, b, accepts(a, b)) for a, b in grid])
# The in-silico stage has no pass criterion, so a submission with zero computation
# and one favourable reviewer is indistinguishable from a validated one.
print('fraction of outcome space accepted (ignoring stage 1):', accepted, '/', len(grid))

# 5. Prior over targets: any one of the 6 unspecified questions can be claimed.
bits = math.log2(n_questions)
print('unspecified target entropy: %.3f bits (claimant chooses the question post hoc)' % bits)

assert len(hits) == 0
assert questions_stated == 0 and n_questions == 6
assert adapter_is_manual and verifier_pending and criteria_stages[0]
assert accepted == 3
print('CONFIRMED: no machine-checkable target, stage 1 unverifiable, acceptance rule is a bare OR')
print(json.dumps({'problem': SPEC['id'], 'loophole': 'tier3 hybrid promises in-silico stage but adapter is manual peer review with pending verifier'}))
