import json

SPEC = {
    'id': 'SOC-20465',
    'title': 'Technology-enabled organization designs for tackling the grand challenges: the case of Giga',
    'domain': 'Social Sciences',
    'field': 'Business & Management',
    'subfield': 'Organizational Behavior & Human Resources',
    'publication_year': 2025,
    'cited_by_count': 4,
    'statement': 'Peer-reviewed open frontier (2025, 4 citations) in Business & Management \u203a Organizational Behavior & Human Resources. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'verification': {
        'tier': 'tier3_hybrid_lab',
        'adapter': 'protocol_peer_review',
        'verifier_repo': 'verifiers/pending/soc-20465',
        'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
        'compute_runs_on': 'contributor_local',
    },
    'bounty': {'amount_usd': 0},
}

STOP = set('the of for a an in to and or on case with'.split())


def toks(s):
    out = []
    cur = ''
    for ch in s.lower():
        if ch.isalnum():
            cur += ch
        else:
            if cur:
                out.append(cur)
            cur = ''
    if cur:
        out.append(cur)
    return out


# 1. The statement carries no information about the title / actual problem
title_tokens = [t for t in toks(SPEC['title']) if t not in STOP]
stmt_tokens = set(toks(SPEC['statement']))
overlap = [t for t in title_tokens if t in stmt_tokens]
print('title content tokens :', title_tokens)
print('overlap with statement:', overlap, '-> count =', len(overlap))
print('mentions Giga?        :', 'giga' in stmt_tokens)

# 2. The statement is a pure template of catalog metadata fields


def render(year, cites, field, subfield):
    return ('Peer-reviewed open frontier (%s, %s citations) in %s \u203a %s. Ready for '
            'anti-loophole formalization, benchmarking, or verifiable breakthroughs.'
            % (year, cites, field, subfield))


rebuilt = render(SPEC['publication_year'], SPEC['cited_by_count'], SPEC['field'], SPEC['subfield'])
print('statement == template(year,cites,field,subfield):', rebuilt == SPEC['statement'])
other = render(2025, 4, SPEC['field'], SPEC['subfield'])
print('A different Org-Behavior paper with same year/cites gets identical statement:', other == SPEC['statement'])

# 3. Criteria contain no observable, threshold, dataset, or numeric tolerance
crit = SPEC['verification']['criteria']
digits = sum(ch.isdigit() for ch in crit)
metric_words = ['threshold', 'metric', 'error', 'p-value', 'score', 'tolerance',
                'sample', 'dataset', 'effect size', 'baseline', 'accuracy', 'rubric']
found_metric = [w for w in metric_words if w in crit.lower()]
print('digits in criteria:', digits, '| metric/threshold words found:', found_metric)

# 4. Tier/domain mismatch: wet/lab tier for an organizational-management case study
lab_words = [w for w in ['lab', 'experimental', 'in-silico'] if w in crit.lower()]
print('tier:', SPEC['verification']['tier'], '| domain:', SPEC['domain'], '| lab words in criteria:', lab_words)
print('verifier_repo is placeholder:', 'pending' in SPEC['verification']['verifier_repo'])
print('bounty usd:', SPEC['bounty']['amount_usd'])

# 5. Literal-reading checker: the only things the criteria demand are a stage-1 item
# and a stage-2 item where stage-2 may be 'expert review' (the 'or' makes lab optional).


def literal_pass(sub):
    s1 = isinstance(sub.get('stage1_screening'), str) and len(sub['stage1_screening']) > 0
    s2 = sub.get('stage2_type') in ('lab_confirmation', 'expert_review') and isinstance(sub.get('stage2_note'), str) and len(sub['stage2_note']) > 0
    return s1 and s2


claim_a = {'stage1_screening': 'Giga-style digital designs raise school connectivity outcomes',
           'stage2_type': 'expert_review', 'stage2_note': 'one reviewer agrees'}
claim_not_a = {'stage1_screening': 'Giga-style digital designs do NOT raise school connectivity outcomes',
               'stage2_type': 'expert_review', 'stage2_note': 'one reviewer agrees'}
empty_content = {'stage1_screening': 'x', 'stage2_type': 'expert_review', 'stage2_note': 'x'}
res = [literal_pass(claim_a), literal_pass(claim_not_a), literal_pass(empty_content)]
print('literal criteria accept claim A / not-A / content-free:', res)

assert len(overlap) == 0
assert 'giga' not in stmt_tokens
assert rebuilt == SPEC['statement']
assert digits == 0 and not found_metric
assert all(res)
print('PROOF OK: statement, criteria and tier give no discriminating, checkable specification for SOC-20465')
