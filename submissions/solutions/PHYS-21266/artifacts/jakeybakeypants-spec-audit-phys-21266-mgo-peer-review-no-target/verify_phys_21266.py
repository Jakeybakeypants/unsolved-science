import json
import math

problem = {
    'id': 'PHYS-21266',
    'title': 'Open Questions on the Thermal Stability of Primary Electronic Centers in Irradiated MgO Single Crystals',
    'statement': 'Peer-reviewed open frontier (2025, 8 citations) in Materials Science > Ceramics & Glass Science. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'verifier_repo': 'verifiers/pending/phys-21266',
}

# Check 1: statement contains no concrete observable, quantity, unit or threshold
quantity_terms = ['K', 'eV', 'kelvin', 'activation', 'annealing', 'absorption', 'EPR',
                  'F center', 'F+', 'V center', 'threshold', 'tolerance', 'dose', 'temperature']
text = problem['statement'] + ' ' + problem['criteria']
hits = [t for t in quantity_terms if (' ' + t.lower() + ' ') in (' ' + text.lower().replace('.', ' ').replace(',', ' ') + ' ')]
print('concrete physical terms in statement+criteria:', hits)
digits = [c for c in text if c.isdigit()]
print('numeric characters in statement+criteria:', ''.join(digits))

# Check 2: the criteria are a generic template shared with any problem
generic = 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.'
print('criteria is generic template:', problem['criteria'] == generic)

# Check 3: title names the physical subject but the statement does not
title_words = set(w.lower().strip('.,') for w in problem['title'].split())
stmt_words = set(w.lower().strip('.,>') for w in problem['statement'].split())
subject = {'mgo', 'irradiated', 'electronic', 'centers', 'thermal', 'stability', 'crystals'}
print('subject words in title:', sorted(subject & title_words))
print('subject words in statement:', sorted(subject & stmt_words))

# Check 4: tier3 'or' disjunction: expert review alone satisfies stage 2
stage2_options = ['experimental lab confirmation', 'expert review']
stage1_pass = True  # 'reproducible in-silico / analytical screening' has no defined test
print('stage1 undefined acceptance test -> always passable:', stage1_pass)

# Demonstrate: two physically contradictory claims both satisfy the spec
def spec_accepts(claim):
    # the only machine-checkable requirement in the spec: a non-empty claim
    return bool(claim.get('text'))

# Arrhenius model: fraction surviving after annealing at T for time t
kB = 8.617333e-5
def surviving(Ea, nu, T, t):
    k = nu * math.exp(-Ea / (kB * T))
    return math.exp(-k * t)

claim_a = {'text': 'F-type centers anneal out below 600 K', 'Ea': 1.0, 'nu': 1e13}
claim_b = {'text': 'F-type centers are stable up to 1500 K', 'Ea': 4.0, 'nu': 1e13}
for c in (claim_a, claim_b):
    s = surviving(c['Ea'], c['nu'], 900.0, 3600.0)
    print(c['text'], '| accepted by spec:', spec_accepts(c), '| surviving fraction at 900K/1h: %.3e' % s)

assert spec_accepts(claim_a) and spec_accepts(claim_b)
assert abs(surviving(1.0, 1e13, 900, 3600) - surviving(4.0, 1e13, 900, 3600)) > 0.9
print('RESULT: mutually contradictory claims (survival ~0 vs ~1) both pass the spec; no center type, observable, temperature protocol, dose, or tolerance is defined.')
