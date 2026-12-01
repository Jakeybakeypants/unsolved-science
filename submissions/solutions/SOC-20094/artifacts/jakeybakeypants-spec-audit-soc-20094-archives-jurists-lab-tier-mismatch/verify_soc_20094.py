import json

spec = {
    'id': 'SOC-20094',
    'title': 'Gli archivi dei giuristi: problemi aperti e possibili soluzioni',
    'domain': 'Social Sciences',
    'field': 'Library & Information Science',
    'subfield': 'Libraries, Archives & Information Services',
    'statement': ('Peer-reviewed open frontier (2026, 0 citations) in Library & Information Science > '
                  'Libraries, Archives & Information Services. Ready for anti-loophole formalization, '
                  'benchmarking, or verifiable breakthroughs.'),
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20094',
    'criteria': ('Two-stage validation: reproducible in-silico / analytical screening followed by '
                 'experimental lab confirmation or expert review.'),
}

def words(s):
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

print('=== Check 1: criteria contain no measurable quantity ===')
digits = sum(c.isdigit() for c in spec['criteria'])
print('digits in criteria:', digits)
assert digits == 0

print('=== Check 2: statement never states the actual problem ===')
title_words = set(words(spec['title']))
stmt_words = set(words(spec['statement']))
overlap = title_words & stmt_words
print('title words:', sorted(title_words))
print('title/statement word overlap:', sorted(overlap), len(overlap))
assert len(overlap) == 0

print('=== Check 3: criteria are domain-independent boilerplate ===')
domain_words = set()
for k in ('domain', 'field', 'subfield', 'title'):
    domain_words |= set(words(spec[k]))
domain_words -= {'of', 'and', 'in', 'the'}
crit_words = set(words(spec['criteria']))
print('domain words found in criteria:', sorted(domain_words & crit_words))
assert not (domain_words & crit_words)

print('=== Check 4: tier/domain mismatch ===')
lab_terms = {'lab', 'experimental'}
wet_entities = {'specimen', 'assay', 'cell', 'reagent', 'sample', 'protein', 'animal'}
all_text = set(words(' '.join(str(v) for v in spec.values())))
print('lab terms in criteria:', sorted(lab_terms & crit_words))
print('wet-lab entities anywhere in spec:', sorted(wet_entities & all_text))
assert (lab_terms & crit_words) and not (wet_entities & all_text)
print('Tier requires lab confirmation for an archival-science (Social Sciences) problem; no lab protocol exists.')

print('=== Check 5: spec-faithful verifier accepts any content ===')
# Only checkable content in the spec: stage 1 = 'reproducible' (same output on rerun),
# stage 2 = 'lab confirmation OR expert review' (self-assertable boolean; no reviewer identity,
# rubric, quorum, or threshold is specified; verifier_repo is 'pending').
def stage1(sub):
    return sub['run']() == sub['run']()

def stage2(sub):
    return bool(sub.get('lab_confirmation') or sub.get('expert_review'))

def accept(sub):
    return stage1(sub) and stage2(sub)

subs = {
    'constant_zero': {'run': lambda: 0, 'expert_review': True},
    'garbage_text': {'run': lambda: 'asdf qwer', 'expert_review': True},
    'claim_archives_should_be_public': {'run': lambda: 'public', 'expert_review': True},
    'claim_archives_should_be_sealed': {'run': lambda: 'sealed', 'expert_review': True},
    'empty_no_review': {'run': lambda: None},
}
res = {k: accept(v) for k, v in subs.items()}
for k, v in res.items():
    print(f'{k:36s} accepted={v}')
assert res['constant_zero'] and res['garbage_text']
assert res['claim_archives_should_be_public'] and res['claim_archives_should_be_sealed']
assert not res['empty_no_review']
print('Contradictory and meaningless submissions are all accepted; the only gate is a self-asserted flag.')

print('=== Check 6: verifier is a placeholder ===')
print('verifier_repo:', spec['verifier_repo'])
assert 'pending' in spec['verifier_repo']

print(json.dumps({'loophole_confirmed': True, 'accepted_nonsense': sum(res.values())}))
