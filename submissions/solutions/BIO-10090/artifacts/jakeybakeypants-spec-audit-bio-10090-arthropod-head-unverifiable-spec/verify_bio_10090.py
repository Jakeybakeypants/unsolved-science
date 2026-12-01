import math

DOTS = chr(46) * 3

spec = {
    'title': 'Arthropod head problem. A long-standing zoological dispute concerning the segmental composition of' + DOTS,
    'subfield': 'Microbiology',
    'statement': 'Arthropod head problem. A long-standing zoological dispute concerning the segmental composition of the heads of the various arthropod groups, and how they are evolutionarily related to each other.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/bio-10090',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

print('=== 1. Title truncation ===')
body = spec['title'][:-3]
assert spec['title'].endswith(DOTS)
assert spec['statement'].startswith(body)
lost = len(spec['statement']) - len(body)
print('title ends mid-phrase with', repr(body[-14:]), '; chars of the problem missing from title =', lost,
      '(%.0f%% of statement)' % (100 * lost / len(spec['statement'])))
print('the title omits the two-part question: segment composition AND inter-group relationships')

print('\n=== 2. Subfield mismatch ===')
micro_kw = ['bacteri', 'archaea', 'virus', 'viral', 'fung', 'microb', 'prokaryot', 'pathogen', 'culture']
zoo_kw = ['arthropod', 'zoolog', 'segment', 'evolution', 'head']
text = spec['statement'].lower()
m = sum(text.count(k) for k in micro_kw)
z = sum(text.count(k) for k in zoo_kw)
print('subfield =', spec['subfield'], '| microbiology keyword hits =', m, '| zoology/evo-devo keyword hits =', z)
assert m == 0 and z >= 4

print('\n=== 3. Criteria contain no observable, threshold or schema ===')
crit = spec['criteria'].lower()
observables = ['segment', 'homolog', 'hox', 'gene', 'phylogen', 'topolog', 'taxon', 'tree', 'fossil', 'neuromere', 'ganglion']
hits = [o for o in observables if o in crit]
digits = [c for c in crit if c.isdigit()]
print('observable terms in criteria:', hits, '| numeric thresholds:', len(digits))
assert not hits and not digits

print('\n=== 4. Tier / adapter / verifier mismatch ===')
print('tier:', spec['tier'], '| adapter:', spec['adapter'], '| verifier_repo:', spec['verifier_repo'])
print('stage 1 demands an in-silico screen but no script, dataset, or metric is specified (repo is a pending placeholder)')
print('stage 2 allows lab confirmation OR expert review, an unbounded OR, so the lab arm is optional and unscored')
assert 'pending' in spec['verifier_repo']

print('\n=== 5. Literal formalization of the criteria accepts contradictory answers ===')
def literal_verifier(payload):
    stage1 = bool(payload.get('insilico_screen_reproducible'))
    stage2 = bool(payload.get('lab_confirmation')) or bool(payload.get('expert_review'))
    return stage1 and stage2

def n_rooted_binary(n):
    r = 1
    for k in range(3, 2 * n - 2, 2):
        r *= k
    return r

n_taxa = 6  # Chelicerata, Pycnogonida, Myriapoda, Crustacea, Hexapoda, Onychophora (outgroup)
total = n_rooted_binary(n_taxa)
assert total == 945
print('rooted binary topologies for', n_taxa, 'taxa =', total)

claim_mandibulata = {
    'topology': '(Onychophora,((Chelicerata,Pycnogonida),(Myriapoda,(Crustacea,Hexapoda))))',
    'head_segments': 6,
    'insilico_screen_reproducible': True,
    'expert_review': True,
}
claim_myriochelata = {
    'topology': '(Onychophora,((Myriapoda,(Chelicerata,Pycnogonida)),(Crustacea,Hexapoda)))',
    'head_segments': 5,
    'insilico_screen_reproducible': True,
    'expert_review': True,
}
claim_nonsense = {
    'topology': '(Hexapoda,(Onychophora,(Crustacea,(Chelicerata,(Myriapoda,Pycnogonida)))))',
    'head_segments': 7,
    'insilico_screen_reproducible': True,
    'expert_review': True,
}
res = [literal_verifier(c) for c in (claim_mandibulata, claim_myriochelata, claim_nonsense)]
print('Mandibulata-style claim accepted :', res[0])
print('Myriochelata-style claim accepted :', res[1], '(contradicts the previous claim)')
print('arbitrary / nonsense claim accepted:', res[2])

accepted = 0
for i in range(total):
    p = {'topology_index': i, 'head_segments': 4 + i % 4,
         'insilico_screen_reproducible': True, 'expert_review': True}
    accepted += literal_verifier(p)
print('accepted payloads: %d / %d topologies (%.0f%%); head-segment counts 4-7 are all accepted too' % (accepted, total, 100 * accepted / total))
assert all(res) and accepted == total

print('\nLOOPHOLE CONFIRMED: the spec has a truncated title, a wrong subfield, a boilerplate criterion with no observable or schema, and a verifier that cannot distinguish correct from contradictory or random answers.')
