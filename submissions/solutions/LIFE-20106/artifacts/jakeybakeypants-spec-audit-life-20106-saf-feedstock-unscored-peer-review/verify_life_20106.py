import json
import math

SPEC = json.loads(r'''
{
  "id": "LIFE-20106",
  "title": "Addressing the Sustainable Aviation Fuel Grand Challenge: Economic and Environmental Insights from Feedstock Optimization",
  "domain": "Life Sciences",
  "subfield": "Crop Science & Agronomy",
  "statement": "Peer-reviewed open frontier (2025, 13 citations) in Agricultural Sciences > Crop Science & Agronomy. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
  "verification": {
    "tier": "tier3_hybrid_lab",
    "adapter": "protocol_peer_review",
    "verifier_repo": "verifiers/pending/life-20106",
    "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
    "compute_runs_on": "contributor_local"
  },
  "source_doi": "10.1021/acs.est.5c05842"
}
''')

print('=== PART 1: structural checks on the LIFE-20106 spec ===')
v = SPEC['verification']
crit = v['criteria'].lower()
stmt = SPEC['statement'].lower()

# (a) criteria contain no numeric threshold, metric, unit, or baseline
has_digit = any(ch.isdigit() for ch in crit)
print('criteria contains any digit/threshold:', has_digit)
assert not has_digit

# (b) statement defines no objective, constraint, decision variable or metric
terms = ['minimi', 'maximi', 'objective', 'constraint', 'threshold', 'metric',
         'gco2', 'per gallon', '$/', 'baseline', 'lca', 'tea', 'mfsp']
found = [t for t in terms if t in stmt or t in crit]
print('objective/constraint/metric terms found in statement+criteria:', found)
assert found == []

# (c) stage 2 is an OR: expert review alone satisfies a 'hybrid_lab' tier
print('stage-2 is disjunctive (lab OR expert review):',
      'lab confirmation or expert review' in crit)
assert 'lab confirmation or expert review' in crit

# (d) verifier is a pending placeholder, no machine-checkable schema
print('verifier_repo is placeholder:', 'pending' in v['verifier_repo'])
assert 'pending' in v['verifier_repo']

# (e) source is an ES&T paper (10.1021/acs.est = Environmental Science & Technology),
# techno-economic / life-cycle optimization, yet tier demands wet-lab-style confirmation
# and the subfield is Crop Science & Agronomy.
print('source DOI prefix is ACS ES&T:', SPEC['source_doi'].startswith('10.1021/acs.est'))
print('tier demands lab confirmation for an economic/environmental optimization paper:',
      'lab' in v['tier'])

print()
print('=== PART 2: identifiability demo (ILLUSTRATIVE toy numbers, not from the paper) ===')
# 'Feedstock optimization' trades cost against carbon intensity (CI).
# With no stated objective, weights, normalization, or units, the 'optimum' is arbitrary.
feeds = {
    'A': (4.0, 45.0),   # (cost $/gal, CI gCO2e/MJ)
    'B': (4.6, 30.0),
    'C': (5.5, 18.0),
    'D': (7.0, 8.0),
}

def best(w, cost_scale=1.0):
    sc = {k: w * c * cost_scale + (1 - w) * ci for k, (c, ci) in feeds.items()}
    return min(sc, key=sc.get)

weights = [i / 100 for i in range(101)]
winners = sorted({best(w) for w in weights})
print('distinct feedstocks that are "optimal" as weight w sweeps 0..1:', winners)
assert len(winners) >= 3

# Every feedstock is Pareto-optimal, so any candidate a submitter proposes is defensible.
def dominated(k):
    c, ci = feeds[k]
    return any(c2 <= c and ci2 <= ci and (c2, ci2) != (c, ci) for c2, ci2 in feeds.values())
print('Pareto-dominated feedstocks:', [k for k in feeds if dominated(k)])
assert not any(dominated(k) for k in feeds)

# Unit sensitivity: same weight, same data, only $/gal -> $/L changes the winner.
L_PER_GAL = 3.78541
w = 0.95
win_gal = best(w, 1.0)
win_l = best(w, 1.0 / L_PER_GAL)
print(f'w={w}: winner with cost in $/gal = {win_gal}; winner with cost in $/L = {win_l}')
assert win_gal != win_l

print()
print('CONCLUSION: the spec fixes no objective, weights, units, baseline fuel, system boundary,')
print('or numeric pass threshold, and its stage-2 check is satisfiable by unspecified "expert review".')
print('Contradictory feedstock recommendations (A vs D) can each be defended as optimal, and the')
print('protocol_peer_review adapter has nothing to score. The problem is not verifiable as written.')
