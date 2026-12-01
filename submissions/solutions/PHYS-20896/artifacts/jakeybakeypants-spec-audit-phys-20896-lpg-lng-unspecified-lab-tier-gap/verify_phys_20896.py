import math

spec = {
    'id': 'PHYS-20896',
    'title': 'UNSOLVED PROBLEMS OF FIRE AND EXPLOSION SAFETY OF ENERGY RESOURCES (LPG AND LNG) AS THE OTHER SIDE OF THE SUCCESS OF THE ENERGY STRATEGY OF THE RUSSIAN FEDERATION',
    'subfield': 'Environmental Engineering',
    'statement': 'Peer-reviewed open frontier (2014, 5 citations) in Engineering > Environmental Engineering. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'verification': {
        'tier': 'tier3_hybrid_lab',
        'adapter': 'protocol_peer_review',
        'verifier_repo': 'verifiers/pending/phys-20896',
        'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
        'compute_runs_on': 'contributor_local',
    },
    'source_url': 'https://doi.org/10.18322/pvb.2014.23.4.42-50.',
}

print('=== PHYS-20896 spec audit ===')

# 1. No concrete observable / quantity / threshold / acceptance number in statement or criteria
phys_terms = ['pressure', 'temperature', 'overpressure', 'kpa', 'kw/m', 'bleve', 'flame', 'lfl', 'flash',
              'pool fire', 'vapor cloud', 'rollover', 'rpt', 'kg', 'threshold', 'tolerance', 'error', 'mass']
text = (spec['statement'] + ' ' + spec['verification']['criteria']).lower()
found = [t for t in phys_terms if t in text]
print('[1] physical observables/acceptance thresholds found in statement+criteria:', found)
assert found == []

# 2. Disjunction in criteria: stage 2 satisfiable by 'expert review' alone
crit = spec['verification']['criteria']
print('[2] tier is', spec['verification']['tier'], '| criteria contains "or expert review":', 'or expert review' in crit)
print('    -> mandatory lab confirmation is NOT enforced; tier3_hybrid_lab label is unenforceable')
assert 'or expert review' in crit

# 3. Verifier is a pending stub, runs on contributor machine, adapter is subjective peer review
v = spec['verification']
print('[3] verifier_repo:', v['verifier_repo'], '| compute_runs_on:', v['compute_runs_on'], '| adapter:', v['adapter'])
print('    pending stub + local compute + human peer review => no deterministic pass/fail; any payload is unfalsifiable')
assert 'pending' in v['verifier_repo']

# 4. Source DOI URL carries trailing punctuation not part of the DOI
url = spec['source_url']
doi_part = url.split('doi.org/')[1]
print('[4] DOI string in spec:', repr(doi_part), '| ends with period:', doi_part.endswith('.'))
print('    canonical DOI would be:', repr(doi_part.rstrip('.')))
assert doi_part.endswith('.')

# 5. Title lumps two physically distinct hazard regimes (LPG vs LNG) with no target fixed
# Adiabatic flash fraction on release to 1 atm: f = 1 - exp(-cp*(T0 - Tb)/hvap)
def flash_fraction(cp, t0, tb, hvap):
    return 1.0 - math.exp(-cp * (t0 - tb) / hvap)

# propane (LPG), stored pressurised at 20 C; Tb = -42 C; cp ~2.5 kJ/kg/K; hvap ~ 428 kJ/kg
f_lpg = flash_fraction(2.5, 20.0, -42.0, 428.0)
# methane (LNG), stored refrigerated at its boiling point, -162 C
f_lng = flash_fraction(3.5, -162.0, -162.0, 510.0)
print('[5] flash fraction on release: LPG(propane, 20C) = %.3f ; LNG(methane, -162C) = %.3f' % (f_lpg, f_lng))
print('    BLEVE/flash-driven hazard exists for LPG but is ~0 for refrigerated LNG; a single unscoped')
print('    "screening" result for one fuel cannot be told apart from a result for the other.')
assert f_lpg > 0.25 and f_lng < 1e-9

# 6. Domain/subfield mismatch
t = spec['title'].lower()
print('[6] title mentions fire/explosion safety:', ('fire' in t and 'explosion' in t), '| subfield:', spec['subfield'])

print('RESULT: spec has no identifiable target, no numeric acceptance rule, an unenforced lab stage, and a pending verifier.')
