import json

spec = {
    'title': 'FIRE EMERGENCY AS AN OBJECT OF FORENSIC ACTIVITY: DIFFICULTIES AND UNSOLVED PROBLEMS',
    'field': 'Engineering',
    'subfield': 'Environmental Engineering',
    'statement': 'Peer-reviewed open frontier (2019, 0 citations) in Engineering > Environmental Engineering. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/phys-21010',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

# 1. Quantitative content of the verification criteria and statement
import string
text = spec['criteria'] + ' ' + spec['statement']
digits = [t for t in text.replace(',', ' ').split() if any(c.isdigit() for c in t)]
print('numeric tokens in statement+criteria:', digits)
print('(only the year 2019 and citation count 0 appear; neither is a target, tolerance or metric)')

metric_words = ['threshold', 'tolerance', 'error', 'accuracy', 'p-value', 'minimum', 'maximum', 'bound', 'metric', 'dataset', 'units', 'seed']
found = [w for w in metric_words if w in text.lower()]
print('metric/threshold vocabulary found:', found)
assert not found

# 2. Escape hatch: 'or expert review' makes stage 2 satisfiable without any lab or computation
stage2_options = [o.strip() for o in spec['criteria'].split('followed by')[1].replace('.', '').split(' or ')]
print('stage-2 alternatives:', stage2_options)

# 3. Toy criteria-compliance check: any payload with the two stage names passes
def criteria_pass(payload):
    return bool(payload.get('in_silico_screening')) and bool(payload.get('expert_review'))

empty_claim = {'in_silico_screening': 'n/a', 'expert_review': 'approved'}
print('content-free payload accepted:', criteria_pass(empty_claim))
assert criteria_pass(empty_claim)

# 4. Verifier does not exist yet and no problem-specific observable is defined
print('verifier_repo is pending placeholder:', 'pending' in spec['verifier_repo'])

# 5. Domain/tier mismatch: title is forensic/fire-investigation practice, not environmental engineering
title_tokens = set(spec['title'].lower().replace(':', ' ').split())
env_tokens = {'pollution', 'water', 'emission', 'waste', 'remediation', 'air', 'soil', 'ecosystem'}
print('title tokens overlapping environmental-engineering vocabulary:', sorted(title_tokens & env_tokens))
assert not (title_tokens & env_tokens)
print('forensic/legal tokens in title:', sorted(title_tokens & {'forensic', 'emergency', 'fire'}))

print(json.dumps({'concrete_target': False, 'machine_checkable': False, 'gameable_by_empty_payload': True}))
