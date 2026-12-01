import hashlib
import json

SPEC = {
    'id': 'SOC-20414',
    'title': 'Introduction: Scaling perspectives on grand challenges in management and organization studies',
    'field': 'Business & Management',
    'subfield': 'Organizational Behavior & Human Resources',
    'statement': ('Peer-reviewed open frontier (2024, 7 citations) in Business & Management > '
                  'Organizational Behavior & Human Resources. Ready for anti-loophole formalization, '
                  'benchmarking, or verifiable breakthroughs.'),
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20414',
    'criteria': ('Two-stage validation: reproducible in-silico / analytical screening followed by '
                 'experimental lab confirmation or expert review.'),
    'compute_runs_on': 'contributor_local',
}

STOP = {'in', 'of', 'on', 'the', 'and', 'a', 'to', 'for', 'or'}


def toks(s):
    out = []
    for w in s.lower().replace('>', ' ').replace('&', ' ').replace(':', ' ').replace(',', ' ').replace('(', ' ').replace(')', ' ').replace('.', ' ').replace('/', ' ').split():
        if w not in STOP and len(w) > 2:
            out.append(w)
    return set(out)


# ---- Check 1: the statement/criteria never state a problem from the title ----
title_t = toks(SPEC['title'])
label_t = toks(SPEC['field']) | toks(SPEC['subfield'])
content_title = title_t - label_t - {'introduction'}
body_t = toks(SPEC['statement']) | toks(SPEC['criteria'])
overlap = content_title & body_t
print('title content words (minus catalog labels):', sorted(content_title))
print('overlap with statement+criteria:', sorted(overlap), '-> count =', len(overlap))
assert len(overlap) == 0

# ---- Check 2: the criteria contain no measurable acceptance quantity ----
crit = SPEC['criteria']
n_digits = sum(ch.isdigit() for ch in crit)
quant_terms = ['threshold', 'tolerance', 'metric', 'dataset', 'sample', 'p-value', 'effect size',
               'baseline', 'reviewers', 'n=', 'score', 'rubric', 'error']
found = [q for q in quant_terms if q in crit.lower()]
print('digits in criteria:', n_digits, '| quantitative terms found:', found)
assert n_digits == 0 and not found

# ---- Check 3: tier/verifier mismatch ----
print('tier:', SPEC['tier'], '| adapter:', SPEC['adapter'], '| repo:', SPEC['verifier_repo'])
assert 'pending' in SPEC['verifier_repo']
assert 'lab confirmation or expert review' in crit  # lab stage is optional via the word "or"
print('Stage 2 reads "lab confirmation OR expert review": the lab stage is optional, and the')
print('source is a journal-issue editorial with no wet-lab or in-silico object to test.')


# ---- Check 4: a literal implementation of the criteria accepts any claim ----
def stage1_reproducible(payload):
    # Only requirement in the text: the screening is 'reproducible'. No target, no metric.
    def run(p):
        return hashlib.sha256(json.dumps(p, sort_keys=True).encode()).hexdigest()
    return run(payload) == run(payload)


def stage2_expert_review(approvals, required=None):
    # No reviewer count, qualification or independence is specified.
    # Any threshold k >= 1 is consistent with the text; k=1 is the minimal reading.
    k = 1 if required is None else required
    return sum(approvals) >= k


def literal_verifier(payload, approvals):
    return stage1_reproducible(payload) and stage2_expert_review(approvals)


contradictory_claims = [
    {'claim': 'Scaling organizations increases worker well-being', 'effect': +0.8},
    {'claim': 'Scaling organizations decreases worker well-being', 'effect': -0.8},
    {'claim': 'Scaling has no effect on worker well-being', 'effect': 0.0},
    {'claim': ''},
    {},
]
results = []
for c in contradictory_claims:
    ok = literal_verifier(c, approvals=[True])  # a single self-nominated reviewer
    results.append(ok)
    print('payload', json.dumps(c), '-> PASS' if ok else '-> FAIL')

assert all(results)
print('Accepted %d/%d mutually contradictory or empty payloads.' % (sum(results), len(results)))
print('The spec cannot distinguish a correct result from an incorrect or empty one;')
print('compute_runs_on=contributor_local means the stage-1 output is self-reported.')
print('RESULT: loophole demonstrated')
