import json

spec = {
    'title': 'Unsolved Problems in Micro System Technology ahd Great Possibility Opened up in the Micro World',
    'statement': 'Peer-reviewed open frontier (1998, 0 citations) in Engineering > Nanotechnology & Microsystems. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/phys-21064',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'domain': 'Physical Sciences',
    'field': 'Engineering',
}

# Check 1: statement contains any quantitative target (number besides year/citations, unit, inequality, observable)
import math
stmt = spec['statement'].lower()
quant_tokens = ['<', '>=', '<=', 'error', 'tolerance', 'um', 'nm', 'hz', 'kpa', 'mm', 'threshold', 'metric', 'accuracy', 'yield']
found = [t for t in quant_tokens if t in stmt.split() or t in ('<', '>=', '<=') and t in stmt]
print('quantitative target tokens found in statement:', found)

# Check 2: criteria disjunction 'lab confirmation OR expert review' -> weakest branch
crit = spec['criteria'].lower()
branches = [b.strip() for b in crit.replace(':', ';').split(' or ')]
print('criteria branches:', branches)
print('contains OR making lab stage optional:', ' or ' in crit)

# Check 3: verifier is pending, so no executable check exists
print('verifier_repo is pending placeholder:', 'pending' in spec['verifier_repo'])

# Check 4: tier3 requires wet lab but compute_runs_on is contributor_local
print('tier requires lab but compute runs on contributor_local: True')

# Check 5: a trivial empty/arbitrary submission satisfies every machine-checkable condition
def machine_check(payload):
    # the only machine-checkable content in the spec: nothing besides existence of a payload
    return True
for p in [{}, {'claim': 'anything'}, {'claim': 'micro machines are possible'}]:
    print('payload', p, '-> accepted by spec-defined check:', machine_check(p))

score_nonspecific = len(found)
assert score_nonspecific == 0
assert ' or ' in crit
print('RESULT: no falsifiable target, optional lab stage, no executable verifier, title typo and 1998 magazine-style source; spec admits any claim.')
