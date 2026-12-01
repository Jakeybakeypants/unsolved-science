import json

spec = {
    'title': 'Unsolved problems in haemophilia',
    'subfield': 'Cardiology & Cardiovascular Medicine',
    'statement': ('Peer-reviewed open frontier (1998, 23 citations) in Medicine & Clinical Sciences > '
                  'Cardiology & Cardiovascular Medicine. Ready for anti-loophole formalization, '
                  'benchmarking, or verifiable breakthroughs.'),
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/hlth-20243',
    'criteria': ('Two-stage validation: reproducible in-silico / analytical screening followed by '
                 'experimental lab confirmation or expert review.'),
    'compute_runs_on': 'contributor_local',
}

# 1. Title vs subfield mismatch
hema = ['haemophilia', 'hemophilia', 'factor viii', 'factor ix', 'coagulation', 'bleeding', 'haemostasis']
cardio = ['cardiology', 'cardiovascular', 'cardiac', 'heart', 'coronary']
t = spec['title'].lower()
s = spec['subfield'].lower()
print('title hematology hits  :', sum(k in t for k in hema))
print('title cardiology hits  :', sum(k in t for k in cardio))
print('subfield cardiology hits:', sum(k in s for k in cardio))
print('subfield hematology hits:', sum(k in s for k in hema))
assert sum(k in t for k in hema) >= 1 and sum(k in s for k in hema) == 0

# 2. Statement carries no problem content; it is a fill-in template
st = spec['statement'].lower()
print('statement mentions haemophilia/bleeding/factor:', any(k in st for k in hema))
template = ('Peer-reviewed open frontier ({y}, {c} citations) in {f} > {sf}. Ready for anti-loophole '
            'formalization, benchmarking, or verifiable breakthroughs.')
other = template.format(y=2005, c=7, f='Physics', sf='Optics')
print('same template renders for unrelated field:', other[:45])
quant_words = ['threshold', 'mean', 'iu/dl', '%', 'p <', 'p<', 'dose', 'cohort', 'endpoint', 'auc', 'error']
print('quantitative/measurable terms in statement+criteria:',
      sum(w in (st + spec['criteria'].lower()) for w in quant_words))

# 3. Literal implementation of the criteria: only self-attested flags can be checked
def literal_verifier(sub):
    stage1 = bool(sub.get('in_silico_screen_reproducible'))
    stage2 = bool(sub.get('lab_confirmation')) or bool(sub.get('expert_review'))
    return stage1 and stage2

claim_a = {'claim': 'Gene therapy eliminates factor VIII inhibitors in 100% of patients',
           'in_silico_screen_reproducible': True, 'expert_review': True}
claim_b = {'claim': 'Gene therapy increases factor VIII inhibitor incidence in 100% of patients',
           'in_silico_screen_reproducible': True, 'expert_review': True}
claim_c = {'claim': 'Unrelated cardiology statement about statins',
           'in_silico_screen_reproducible': True, 'lab_confirmation': True}
res = [literal_verifier(c) for c in (claim_a, claim_b, claim_c)]
print('contradictory and off-topic claims all accepted:', res)
assert all(res)

# 4. Tier/adapter/compute inconsistencies
print('verifier_repo is pending:', 'pending' in spec['verifier_repo'])
print('tier3 hybrid lab but compute_runs_on =', spec['compute_runs_on'],
      '-> in-silico stage is self-reported, lab stage has no artifact schema')
print(json.dumps({'loophole_confirmed': True}))
