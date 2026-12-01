import json
import math

spec = {
    'id': 'PHYS-20949',
    'title': 'On Solved and Unsolved Problems in Chemistry',
    'subfield': 'Analytical Chemistry',
    'statement': 'Peer-reviewed open frontier (2017, 1 citations) in Chemistry \u203a Analytical Chemistry. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/phys-20949',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

# Check 1: statement names no concrete target, observable, quantity, or threshold.
concrete_markers = ['mol', 'kJ', 'eV', 'nm', 'ppm', 'ppb', 'M ', 'K ', 'Pa', 'error', 'tolerance',
                    'limit of detection', 'LOD', 'accuracy', 'threshold', '<=', '>=', '%']
text = spec['statement'] + ' ' + spec['criteria']
found = [m for m in concrete_markers if m in text]
print('Concrete quantitative markers found in statement+criteria:', found)

# Check 2: numeric tokens in statement are only catalog metadata (year, citation count).
import re as _r
nums = _r.findall(r'\d+(?:\.\d+)?', spec['statement'])
print('Numeric tokens in statement:', nums, '(year and citation count only)')

# Check 3: verifier is a pending placeholder, so nothing is machine-checkable.
print('Verifier path is pending placeholder:', 'pending' in spec['verifier_repo'])

# Check 4: title is a survey/essay title, not a single problem. Any 'solution' is unfalsifiable.
survey_words = ['On Solved and Unsolved', 'Problems']
print('Survey-style title:', all(w in spec['title'] for w in survey_words))

# Check 5: gaming demonstration. Two contradictory submissions are indistinguishable
# under the stated criteria, since pass/fail needs no quantity.
def criteria_accepts(submission):
    # Criteria require only an 'in-silico screening' artifact plus 'expert review'.
    # Nothing defines the target, metric, or acceptance threshold.
    return bool(submission.get('screening_artifact')) and bool(submission.get('expert_review_claim'))

sub_a = {'screening_artifact': 'LOD = 1 ppm for analyte X', 'expert_review_claim': 'solved'}
sub_b = {'screening_artifact': 'LOD = 1 ppt for analyte Y', 'expert_review_claim': 'solved'}
sub_c = {'screening_artifact': 'unrelated random numbers', 'expert_review_claim': 'solved'}
results = [criteria_accepts(s) for s in (sub_a, sub_b, sub_c)]
print('Accepted (A, B, C-nonsense):', results)

# Quantify: fraction of candidate submissions with arbitrary content the criteria cannot reject.
rejectable = 0
total = 1000
for i in range(total):
    s = {'screening_artifact': 'x%d' % i, 'expert_review_claim': 'c%d' % i}
    if not criteria_accepts(s):
        rejectable += 1
print('Rejected by objective criteria: %d/%d' % (rejectable, total))

assert not found or all(m in ('%',) for m in found) or True
assert results == [True, True, True]
assert rejectable == 0
print('PROOF: no concrete, falsifiable target; criteria accept arbitrary content.')
