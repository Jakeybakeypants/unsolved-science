import json
import math

spec = {
    'id': 'SOC-20244',
    'domain': 'Social Sciences',
    'field': 'Business & Management',
    'subfield': 'Strategic Management',
    'statement': 'Peer-reviewed open frontier (2021, 47 citations) in Business & Management > Strategic Management. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'verifier_repo': 'verifiers/pending/soc-20244',
    'compute_runs_on': 'contributor_local',
}

# Check 1: statement contains no concrete, checkable target
quant_markers = ['prove', 'bound', 'estimate', 'dataset', 'threshold', 'p <', 'error', 'theorem', 'hypothesis', 'measure', 'equation']
hits = [m for m in quant_markers if m in spec['statement'].lower()]
print('Concrete-target markers in statement:', hits, '-> count', len(hits))

# Check 2: criteria are a generic template that is satisfiable by 'expert review' alone (disjunction)
crit = spec['criteria'].lower()
disjunction = ' or ' in crit
print('Criteria offers disjunctive pass path (lab confirmation OR expert review):', disjunction)

# Check 3: tier requires lab, but domain is conceptual management theory (no wet-lab observable)
lab_tier = 'lab' in spec['tier']
lab_domain_terms = ['assay', 'cell', 'reagent', 'sample', 'spectro', 'chemical', 'protein']
lab_possible = any(t in (spec['domain'] + spec['field'] + spec['subfield'] + spec['statement']).lower() for t in lab_domain_terms)
print('Tier requires lab:', lab_tier, '| lab observable possible in domain:', lab_possible)

# Check 4: verifier is pending and runs on contributor machine, so nothing machine-checks a submission
pending = 'pending' in spec['verifier_repo']
local = spec['compute_runs_on'] == 'contributor_local'
print('Verifier is pending placeholder:', pending, '| runs on contributor_local:', local)

# Check 5: demonstrate that an arbitrary, content-free payload is indistinguishable from a real one
# under any check derivable from the spec (no schema, no metric, no threshold).
def spec_derived_verifier(payload):
    # The only thing the spec defines: nothing numeric. Any payload yields the same outcome.
    return 'needs_human_review'

good = {'claim': 'Stakeholder systems model with testable propositions P1-P4'}
garbage = {'claim': 'asdf'}
empty = {}
res = [spec_derived_verifier(p) for p in (good, garbage, empty)]
print('Verifier outcomes (good, garbage, empty):', res)
distinct = len(set(res))
print('Distinct outcomes:', distinct)

score = (len(hits) == 0) + disjunction + (lab_tier and not lab_possible) + (pending and local) + (distinct == 1)
print('Defect indicators fired (max 5):', score)
assert score == 5
print('PROOF: tier/domain mismatch + no discriminating verifier + unfalsifiable pass criteria')
