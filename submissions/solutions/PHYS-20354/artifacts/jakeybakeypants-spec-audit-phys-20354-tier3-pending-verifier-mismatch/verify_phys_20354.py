import json
import math

spec = {
    'id': 'PHYS-20354',
    'title': 'Open problems in the theory of microwave heating',
    'field': 'Chemistry',
    'subfield': 'Organic Chemistry',
    'statement': 'Peer-reviewed open frontier (2022, 0 citations) in Chemistry > Organic Chemistry. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/phys-20354',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

# Check 1: statement contains no concrete observable, quantity, threshold or unit
quantity_words = ['W/m', 'GHz', 'MHz', 'K', 'loss tangent', 'permittivity', 'penetration depth',
                  'temperature', 'power density', 'tolerance', 'threshold', '<', '>=', 'error']
stmt = spec['statement'] + ' ' + spec['criteria']
found = [w for w in quantity_words if w.lower() in stmt.lower()]
print('Quantitative terms found in statement+criteria:', found)

# Check 2: verifier is pending, so nothing executable exists
print('verifier_repo is pending placeholder:', 'pending' in spec['verifier_repo'])

# Check 3: the criteria disjunction 'lab confirmation OR expert review' is
# satisfied by the weaker branch. Model pass probability.
# Stage 1 'reproducible screening' has no defined metric -> any output passes.
def stage1(submission):
    return True  # no metric, tolerance, or reference data specified

def stage2(submission, branch):
    # 'lab confirmation OR expert review': weaker branch needs no measurement
    return branch == 'expert_review'

# Gaming submission: trivially unfalsifiable microwave-heating claim
subs = [
    {'claim': 'heating is purely thermal'},
    {'claim': 'heating is purely non-thermal'},
    {'claim': 'volumetric heating rate = 0'},
]
results = [stage1(s) and stage2(s, 'expert_review') for s in subs]
print('Mutually contradictory claims all accepted:', results)
assert all(results)

# Check 4: domain mismatch. Microwave heating theory is electromagnetics /
# physical chemistry, while subfield labelled Organic Chemistry; tier3 lab needs
# a defined assay, absent here.
# Quantitative sanity: microwave penetration depth is frequency/material dependent,
# i.e. an unidentified parameter. Show 2 orders of magnitude spread at 2.45 GHz.
c = 299792458.0
f = 2.45e9
def pen_depth(eps_r, tan_d):
    # Dp = c / (2*pi*f*sqrt(2*eps_r)*sqrt(sqrt(1+tan_d**2)-1))
    return c / (2 * math.pi * f * math.sqrt(2 * eps_r) * math.sqrt(math.sqrt(1 + tan_d ** 2) - 1))
for name, e, t in [('water 25C', 78, 0.157), ('ethanol', 24, 0.25), ('hexane', 1.9, 0.0004)]:
    print(name, 'penetration depth (m): %.4g' % pen_depth(e, t))
print('Spec fixes no solvent, frequency or observable; observable conflation (bulk T vs local T) unresolved.')
print(json.dumps({'accepted_contradictory': len(results), 'quantitative_terms': len(found)}))
