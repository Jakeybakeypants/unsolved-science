import json

SPEC = {
    'id': 'SOC-20268',
    'title': 'Action research for impact in addressing the grand challenges',
    'domain': 'Social Sciences',
    'field': 'Business & Management',
    'subfield': 'Organizational Behavior & Human Resources',
    'statement': 'Peer-reviewed open frontier (2024, 33 citations) in Business & Management > Organizational Behavior & Human Resources. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'verification': {
        'tier': 'tier3_hybrid_lab',
        'adapter': 'protocol_peer_review',
        'verifier_repo': 'verifiers/pending/soc-20268',
        'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
        'compute_runs_on': 'contributor_local',
    },
}

STOP = {'for', 'the', 'in', 'of', 'to', 'and', 'a', 'an', 'on', 'or', 'is', 'at', 'with'}


def toks(s):
    out = []
    for w in s.lower().replace('>', ' ').replace(',', ' ').replace('.', ' ').replace('(', ' ').replace(')', ' ').split():
        if w not in STOP and not w.isdigit():
            out.append(w)
    return set(out)


print('=== Check 1: statement carries no problem-specific content ===')
title_t = toks(SPEC['title'])
stmt_t = toks(SPEC['statement'])
content_title = {'action', 'research', 'impact', 'addressing', 'grand', 'challenges'}
overlap = content_title & stmt_t
print('title content words:', sorted(content_title))
print('appearing in statement:', sorted(overlap))
assert len(overlap) == 0
print('=> statement never mentions action research, impact or grand challenges; no concrete open question is defined')

print()
print('=== Check 2: tier/adapter/criteria mismatch with domain ===')
v = SPEC['verification']
crit = v['criteria'].lower()
lab_terms = [t for t in ('in-silico', 'experimental lab', 'lab confirmation') if t in crit]
print('domain/field:', SPEC['domain'], '/', SPEC['field'])
print('tier:', v['tier'], '| adapter:', v['adapter'])
print('wet-lab/in-silico terms in criteria:', lab_terms)
assert 'lab' in v['tier'] and SPEC['domain'] == 'Social Sciences'
print('=> a hybrid LAB tier is assigned to organizational-behavior action research (field interventions with organizations, no bench/lab assay). Stage 2 collapses into the unspecified branch "or expert review".')

print()
print('=== Check 3: no measurable acceptance parameters ===')
needed = ['threshold', 'metric', 'dataset', 'effect size', 'sample size', 'seed', 'pass', 'reviewer', 'rubric', 'baseline', 'n=']
missing = [k for k in needed if k not in crit]
has_digit = any(ch.isdigit() for ch in v['criteria'])
print('missing parameters:', missing)
print('any numeric value in criteria:', has_digit)
print('verifier_repo:', v['verifier_repo'], '(pending placeholder)')
assert len(missing) == len(needed) and not has_digit

print()
print('=== Check 4: literal implementation of criteria cannot discriminate ===')
# The only operational content: stage1 = some analytical artifact exists,
# stage2 = lab confirmation OR expert review (an attestation flag).
def literal_verifier(sub):
    stage1 = len(sub.get('analysis', '').strip()) > 0
    stage2 = bool(sub.get('lab_confirmation')) or bool(sub.get('expert_review'))
    return stage1 and stage2

subs = {
    'claims action research raises impact': {'analysis': 'Action research increases societal impact.', 'expert_review': True},
    'claims the exact opposite': {'analysis': 'Action research decreases societal impact.', 'expert_review': True},
    'unrelated filler text': {'analysis': 'lorem ipsum', 'expert_review': True},
    'self-attested review, no data': {'analysis': 'x', 'lab_confirmation': 'trust me'},
}
res = {k: literal_verifier(s) for k, s in subs.items()}
for k, r in res.items():
    print('%-36s -> %s' % (k, 'PASS' if r else 'FAIL'))
assert all(res.values())
print('=> contradictory, unrelated and unsupported claims all pass; the spec has no falsifiable target, so any outcome is accepted.')

print()
print(json.dumps({'loophole_confirmed': True, 'checks_passed': 4}))
