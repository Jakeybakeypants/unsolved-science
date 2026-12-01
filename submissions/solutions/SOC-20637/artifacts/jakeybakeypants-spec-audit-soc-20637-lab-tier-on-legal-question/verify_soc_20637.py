import string

spec = {
    'title': 'Open Questions Regarding Aiding and Abetting Liability in International Criminal Law: A Case Study of icty and ictr Jurisprudence',
    'statement': 'Peer-reviewed open frontier (2016, 8 citations) in Political Science › International Relations. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

def tokens(text):
    t = text.lower()
    for ch in string.punctuation.replace('-', ''):
        t = t.replace(ch, ' ')
    return set(w.strip('-') for w in t.split())

legal_terms = ['aiding', 'abetting', 'icty', 'ictr', 'liability', 'jurisprudence',
               'tribunal', 'knowledge', 'perisic', 'sainovic', 'chamber', 'actus', 'mens']
lab_terms = ['in-silico', 'screening', 'experimental', 'lab', 'analytical']

print('== Check 1: legal content in the operative fields ==')
t_title = tokens(spec['title'])
t_stmt = tokens(spec['statement'])
t_crit = tokens(spec['criteria'])
in_title = sorted(w for w in legal_terms if w in t_title)
in_stmt = sorted(w for w in legal_terms if w in t_stmt)
in_crit = sorted(w for w in legal_terms if w in t_crit)
print('legal terms in title    :', in_title)
print('legal terms in statement:', in_stmt)
print('legal terms in criteria :', in_crit)
assert len(in_title) >= 4
assert len(in_stmt) == 0 and len(in_crit) == 0

print('\n== Check 2: criteria are generic compute/lab template ==')
lab_hits = sorted(w for w in lab_terms if w in t_crit)
print('lab/compute terms in criteria:', lab_hits)
assert len(lab_hits) >= 4
digits = sum(ch.isdigit() for ch in spec['criteria'])
print('numeric characters in criteria (thresholds, N, tolerances):', digits)
assert digits == 0

print('\n== Check 3: stage 2 is disjunctive, so the lab arm is optional ==')
stage2 = spec['criteria'].split('followed by')[1].strip().rstrip('.')
alternatives = [a.strip() for a in stage2.split(' or ')]
print('stage-2 alternatives:', alternatives)
assert len(alternatives) == 2 and 'expert review' in alternatives

print('\n== Check 4: verdict derived only from the criteria cannot separate contradictory answers ==')

def criteria_verdict(sub):
    # Only features the criteria define: stage-1 attestation and (lab or expert review) attestation.
    stage1 = sub['insilico_or_analytical_attested']
    stage2 = sub['lab_attested'] or sub['expert_review_attested']
    return bool(stage1 and stage2)

# Real, mutually contradictory positions on the actual legal question:
# ICTY Appeals Chamber Perisic (2013): 'specific direction' IS an element of aiding and abetting.
# ICTY Appeals Chamber Sainovic et al. (2014): it is NOT an element under customary law.
sub_a = {'claim': 'specific direction is an element of aiding and abetting',
         'insilico_or_analytical_attested': True, 'lab_attested': False, 'expert_review_attested': True}
sub_b = {'claim': 'specific direction is NOT an element of aiding and abetting',
         'insilico_or_analytical_attested': True, 'lab_attested': False, 'expert_review_attested': True}
sub_c = {'claim': 'arbitrary unrelated text',
         'insilico_or_analytical_attested': True, 'lab_attested': False, 'expert_review_attested': True}
sub_d = {'claim': 'real analysis without any self-attested flag',
         'insilico_or_analytical_attested': False, 'lab_attested': False, 'expert_review_attested': False}

res = {s['claim']: criteria_verdict(s) for s in (sub_a, sub_b, sub_c, sub_d)}
for k, v in res.items():
    print('accepted=%s  <- %s' % (v, k))

assert res[sub_a['claim']] is True and res[sub_b['claim']] is True
assert res[sub_a['claim']] == res[sub_b['claim']] == res[sub_c['claim']]
assert res[sub_d['claim']] is False

print('\nRESULT: the spec has zero legal content in statement/criteria and no numeric acceptance threshold.')
print('Its tier3_hybrid_lab / protocol_peer_review label demands in-silico screening and lab confirmation,')
print('which are undefined for a doctrinal question. Mutually contradictory legal claims score identically,')
print('and acceptance depends on self-attested flags, not on the content of the claim.')
print('VERIFIED: tier/verifier mismatch and unfalsifiable criteria demonstrated.')
