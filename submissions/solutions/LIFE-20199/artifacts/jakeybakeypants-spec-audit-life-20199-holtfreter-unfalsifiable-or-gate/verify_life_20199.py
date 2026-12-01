import json
import random

SPEC = {
    'id': 'LIFE-20199',
    'title': 'Holtfreter revisited: Unsolved problems in amphibian morphogenesis',
    'subfield': 'Stem Cell & Regenerative Medicine',
    'statement': ('Peer-reviewed open frontier (1996, 6 citations) in Biomedical Sciences > '
                  'Stem Cell & Regenerative Medicine. Ready for anti-loophole formalization, '
                  'benchmarking, or verifiable breakthroughs.'),
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/life-20199',
    'criteria': ('Two-stage validation: reproducible in-silico / analytical screening followed by '
                 'experimental lab confirmation or expert review.'),
}

# ---- Check 1: the statement defines no concrete problem or measurable quantity ----
tokens = [t.strip('(),.;:>') for t in SPEC['statement'].split()]
numeric = [t for t in tokens if t.isdigit()]
print('Numeric tokens in statement:', numeric, '(only year and citation count)')
observable_words = ['gastrulation', 'xenopus', 'axolotl', 'induction', 'convergent', 'extension',
                    'blastopore', 'organizer', 'threshold', 'p-value', 'fold', 'percent', 'embryo']
found = [w for w in observable_words if w in SPEC['statement'].lower() or w in SPEC['criteria'].lower()]
print('Biological observables / thresholds in statement+criteria:', found)
assert numeric == ['1996', '6'] and found == []

# ---- Check 2: the criteria are a disjunction, so lab confirmation is optional ----
crit = SPEC['criteria']
assert ' or ' in crit
stage2 = crit.split('followed by')[1].strip().rstrip('.')
alternatives = [a.strip() for a in stage2.split(' or ')]
print('Stage-2 alternatives:', alternatives)
print('Tier is', SPEC['tier'], 'but the lab arm is only one branch of an OR')


def literal_verifier(payload):
    # Literal formalisation of the criteria. Stage 1 has no metric or threshold,
    # so only a self-reported flag can be checked. Stage 2 is lab OR expert.
    stage1 = bool(payload.get('in_silico_screen_done'))
    stage2 = bool(payload.get('lab_confirmed')) or bool(payload.get('expert_review_passed'))
    return stage1 and stage2


# ---- Check 3: fuzz with scientifically nonsensical payloads and no wet-lab data ----
random.seed(0)
claims = [
    'Amphibian gastrulation requires zero cell movement',
    'Holtfreter tissue affinity is independent of any molecule and of time',
    'Random string ' + str(random.random()),
    '',
    'Morphogenesis solved: p = 7.3 (impossible)',
]
N = 1000
passed = 0
lab_used = 0
for i in range(N):
    payload = {
        'in_silico_screen_done': True,
        'lab_confirmed': False,        # no wet-lab data at all
        'expert_review_passed': True,  # satisfied via the OR branch
        'claim': random.choice(claims),
        'noise': [random.random() for _ in range(3)],
    }
    lab_used += payload['lab_confirmed']
    passed += literal_verifier(payload)
print(f'Junk/contradictory payloads accepted: {passed}/{N}, with lab confirmations used: {lab_used}')
assert passed == N and lab_used == 0

# The verdict does not depend on the content of the claim, so the verifier is constant in content.
variants = {literal_verifier({'in_silico_screen_done': True, 'expert_review_passed': True, 'claim': c})
            for c in claims}
print('Distinct verdicts across contradictory claims:', variants)
assert variants == {True}

# ---- Check 4: subfield / topic mismatch (title vs taxonomy) ----
title = SPEC['title'].lower()
dev_kw = ['morphogenesis', 'amphibian', 'holtfreter']
stem_kw = ['stem cell', 'regenerat', 'pluripot', 'iPSC', 'organoid', 'differentiation']
dev_hits = [k for k in dev_kw if k in title]
stem_hits = [k for k in stem_kw if k.lower() in title]
print('Developmental-biology keywords in title:', dev_hits)
print('Stem-cell/regeneration keywords in title:', stem_hits)
assert len(dev_hits) == 3 and stem_hits == []

# ---- Check 5: no executable verifier exists ----
print('verifier_repo =', SPEC['verifier_repo'], '(pending placeholder)')
assert 'pending' in SPEC['verifier_repo']
print('RESULT: spec admits a no-lab, content-independent pass and is not machine-checkable.')
