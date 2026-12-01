import math

spec = {
    'title': 'How do turbidite systems behave from the hydrogeological point of view? New insights and open questions coming from an interdisciplinary work in southern Italy',
    'statement': 'Peer-reviewed open frontier (2022, 3 citations) in Earth & Planetary Sciences > Geology & Geochemistry. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/phys-21305',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

print('=== Check 1: statement and criteria contain no domain-specific content ===')
domain_terms = ['turbidite', 'hydrogeolog', 'aquifer', 'conductivity', 'permeab', 'spring',
                'discharge', 'italy', 'sandstone', 'pelite', 'transmissivity', 'm/s']
st = spec['statement'].lower()
cr = spec['criteria'].lower()
hits_st = [t for t in domain_terms if t in st]
hits_cr = [t for t in domain_terms if t in cr]
print('domain terms in statement:', hits_st)
print('domain terms in criteria :', hits_cr)
has_number_unit = any(ch.isdigit() for ch in cr)
print('criteria contain any numeric threshold/tolerance:', has_number_unit)
assert not hits_st and not hits_cr and not has_number_unit

print()
print('=== Check 2: stage-2 gate is satisfiable without any lab work ===')
def stage1(sub):
    # criteria define no metric or threshold, so the only possible rule is a claim flag
    return bool(sub.get('claims_analytical_screening'))

def stage2(sub):
    # 'experimental lab confirmation OR expert review'
    return bool(sub.get('lab_confirmation')) or bool(sub.get('expert_review'))

def passes(sub):
    return stage1(sub) and stage2(sub)

empty_sub = {'claims_analytical_screening': True, 'lab_confirmation': False,
             'expert_review': True, 'data': None, 'observable': None}
print('submission with no data, no observable, no lab ->', passes(empty_sub))
assert passes(empty_sub)
print('the lab-based tier3_hybrid_lab label is bypassed; the reviewer is unspecified and the pass rule has no quantity')

print()
print('=== Check 3: the hydrogeological behaviour has no defined observable (anisotropy) ===')
# Turbidite = alternating sandstone (permeable) and pelite (tight) layers.
K_sand = 1e-5   # m/s, typical fractured/porous arenite
K_pel = 1e-9    # m/s, typical pelite
print('sand_frac   Kh_parallel(m/s)  Kv_normal(m/s)   Kh/Kv')
rows = []
for f in [0.1, 0.3, 0.5, 0.7, 0.9]:
    Kh = f * K_sand + (1 - f) * K_pel          # arithmetic mean (flow parallel to bedding)
    Kv = 1.0 / (f / K_sand + (1 - f) / K_pel)  # harmonic mean (flow across bedding)
    rows.append((f, Kh, Kv))
    print('%.1f        %.3e        %.3e       %.1f' % (f, Kh, Kv, Kh / Kv))

f, Kh, Kv = rows[2]
ratio_obs = Kh / Kv
Kh_lo, Kh_hi = rows[0][1], rows[-1][1]
print()
print('At sand fraction 0.5 the two equally plausible effective K values differ by x%.0f' % ratio_obs)
print('Across sand fraction 0.1-0.9, Kh alone varies by x%.0f' % (Kh_hi / Kh_lo))
assert ratio_obs > 1000
assert Kh_hi / Kh_lo > 8
print('orders of magnitude of ambiguity: %.1f' % math.log10(ratio_obs))
print()
print('A verifier that only says "analytical screening" cannot decide which effective K')
print('(Kh, Kv, bulk, fracture-network, spring-discharge based) or which sand/pelite ratio')
print('is the claimed answer. Contradictory submissions are equally valid.')

print()
print('=== Check 4: verifier is absent ===')
print('verifier_repo =', spec['verifier_repo'], '(pending); adapter =', spec['adapter'])
assert 'pending' in spec['verifier_repo']
print('RESULT: spec is a generic template; no problem, observable, dataset, metric, tolerance or acceptance rule is defined.')
