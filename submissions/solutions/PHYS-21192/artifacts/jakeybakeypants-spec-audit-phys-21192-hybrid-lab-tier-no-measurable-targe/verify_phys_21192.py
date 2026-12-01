import itertools

SPEC = {
    'id': 'PHYS-21192',
    'title': 'Cu2ZnSn(S,Se)4 from annealing of compound co-sputtered precursors - Recent results and open questions',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/phys-21192',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

# Literal formalization of the criteria sentence:
# stage 1: reproducible in-silico / analytical screening
# stage 2: (experimental lab confirmation) OR (expert review)
def gate(sub):
    stage1 = sub['screening_reproducible']
    stage2 = sub['lab_confirmed'] or sub['expert_review_ok']
    return bool(stage1 and stage2)

print('=== Part 1: the lab stage is optional (tier3_hybrid_lab is not enforced) ===')
passing = []
lab_free_passing = []
for s1, lab, exp in itertools.product([False, True], repeat=3):
    sub = {'screening_reproducible': s1, 'lab_confirmed': lab, 'expert_review_ok': exp}
    ok = gate(sub)
    print('screen=%-5s lab=%-5s expert=%-5s -> pass=%s' % (s1, lab, exp, ok))
    if ok:
        passing.append(sub)
        if not lab:
            lab_free_passing.append(sub)
print('passing combinations:', len(passing), 'of 8; passing with NO lab work:', len(lab_free_passing))
assert len(lab_free_passing) >= 1

print()
print('=== Part 2: no measurable target, so any claimed value passes ===')
N = 1001
n_pass = 0
n_unphysical = 0
for i in range(N):
    eff = -5.0 + 205.0 * i / (N - 1)   # claimed device efficiency from -5 % to 200 %
    sub = {
        'screening_reproducible': True,   # any script that reruns deterministically
        'lab_confirmed': False,           # no experiment performed
        'expert_review_ok': True,         # single reviewer sign-off
        'claimed_efficiency_pct': eff,    # never read by the gate
    }
    if gate(sub):
        n_pass += 1
    if eff < 0 or eff > 33.0:             # outside any physical value for a 1.0-1.5 eV absorber (SQ limit ~ 33 %)
        n_unphysical += 1
print('claimed efficiencies tested:', N)
print('accepted by gate:', n_pass)
print('of which physically impossible (<0 % or >33 %):', n_unphysical)
assert n_pass == N and n_unphysical > 0

print()
print('=== Part 3: criteria text contains no quantitative acceptance quantity ===')
words = set(w.strip('.,:;/()').lower() for w in SPEC['criteria'].split())
required_terms = ['ev', '%', 'threshold', 'efficiency', 'bandgap', 'voc', 'composition', 'tolerance',
                  'kesterite', 'czts', 'cztsse', 'anneal', 'annealing', 'temperature', 'sputtered', 'sputtering',
                  'secondary', 'phase', 'jsc', 'fill', 'factor']
found = [t for t in required_terms if t in words]
print('material / metric / threshold terms found in criteria:', found)
print('verifier_repo is a pending stub:', SPEC['verifier_repo'])
assert found == []

print()
print('RESULT: with the formalization above the gate accepts lab-free submissions and any numeric claim,')
print('including physically impossible ones. The tier name promises lab validation but the text does not require it.')
