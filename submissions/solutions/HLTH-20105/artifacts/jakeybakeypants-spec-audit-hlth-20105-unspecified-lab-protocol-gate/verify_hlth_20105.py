import json

spec = {
    'id': 'HLTH-20105',
    'title': 'Grand challenges in magnetic capsule endoscopy',
    'field': 'Medicine & Clinical Sciences',
    'subfield': 'Gastroenterology & Hepatology',
    'statement': 'Peer-reviewed open frontier (2013, 18 citations) in Medicine & Clinical Sciences \u203a Gastroenterology & Hepatology. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/hlth-20105',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'compute_runs_on': 'contributor_local',
}

def words(text):
    out = []
    cur = ''
    for ch in text.lower():
        if ch.isalnum():
            cur += ch
        else:
            if cur:
                out.append(cur)
            cur = ''
    if cur:
        out.append(cur)
    return out

# 1. Statement vs title: topic words never appear in the statement
topic = {'magnetic', 'capsule', 'endoscopy', 'grand', 'challenges'}
stmt_words = set(words(spec['statement']))
overlap = sorted(topic & stmt_words)
print('title topic words found in statement:', overlap, 'count =', len(overlap))

# 2. Statement is pure template: rebuild it from metadata only
def render(year, cites, field, sub):
    return ('Peer-reviewed open frontier (%d, %d citations) in %s \u203a %s. '
            'Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.') % (year, cites, field, sub)

rebuilt = render(2013, 18, spec['field'], spec['subfield'])
print('statement reproduced exactly from metadata only:', rebuilt == spec['statement'])
other = render(2013, 18, 'Physics', 'Optics')
shared = len(set(words(other)) & set(words(spec['statement'])))
print('word overlap with an unrelated Physics/Optics entry:', shared, 'of', len(set(words(spec['statement']))))

# 3. Criteria contain no quantitative or metric content
metric_terms = {'mm', 'percent', 'accuracy', 'sensitivity', 'specificity', 'threshold',
                'tolerance', 'dataset', 'metric', 'localization', 'force', 'torque',
                'latency', 'cohort', 'endpoint', 'pvalue', 'auc'}
crit_words = set(words(spec['criteria']))
found = sorted(metric_terms & crit_words)
digits = sum(ch.isdigit() for ch in spec['criteria'])
print('metric terms in criteria:', found, 'count =', len(found))
print('digits in criteria:', digits)

# 4. Tier / adapter / runtime mismatch
lab_stage_local = spec['compute_runs_on'] == 'contributor_local' and spec['tier'] == 'tier3_hybrid_lab'
print('tier3 lab stage but runs_on =', spec['compute_runs_on'], '-> mismatch:', lab_stage_local)
print('verifier repo is pending placeholder:', 'pending' in spec['verifier_repo'])

# 5. Gaming: any free text passes a criterion with no acceptance rule
submissions = [
    {'text': 'Magnetic capsules are hard; more research needed.'},
    {'text': 'Unrelated claim about dark matter.'},
    {'text': ''},
]

def spec_defined_check(sub):
    # The only rule the spec supplies that a program could evaluate: none.
    rules = [w for w in crit_words if w in metric_terms]
    return all(rule in sub['text'].lower() for rule in rules)

results = [spec_defined_check(s) for s in submissions]
print('submissions passing the spec-defined check (vacuous):', results)
print('even empty and off-topic text passes:', all(results))

assert overlap == []
assert rebuilt == spec['statement']
assert found == [] and digits == 0
assert lab_stage_local
assert all(results)
print(json.dumps({'concrete_target': False, 'acceptance_rule': False, 'machine_checkable': False}))
print('PROOF OK: HLTH-20105 has no concrete target, no acceptance rule, and a tier/runtime mismatch')
