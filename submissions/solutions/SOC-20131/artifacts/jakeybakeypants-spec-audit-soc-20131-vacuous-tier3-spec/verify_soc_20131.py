import json
import math

# Catalog record fields for SOC-20131 (copied from the problem spec).
record = {
    'id': 'SOC-20131',
    'title': 'The Open Problems of Italian Complementary Social Security',
    'domain': 'Social Sciences',
    'subfield': 'Political Economy',
    'statement': 'Peer-reviewed open frontier (2007, 0 citations) in Political Science > Political Economy. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'verifier_repo': 'verifiers/pending/soc-20131',
}

# Check 1: statement contains no concrete target (no number, unit, quantity, or named estimand).
stmt = record['statement']
quant_terms = ['estimate', 'rate', 'ratio', 'bound', 'theorem', 'prove', 'minimi', 'maximi', 'percent', '%', 'coefficient', 'replacement']
hits = [t for t in quant_terms if t in stmt.lower()]
digits = [c for c in stmt if c.isdigit()]
# the only digits are the publication year and citation count (metadata, not targets)
print('quantitative-target terms found in statement:', hits)
print('digit characters in statement:', ''.join(digits), '(year 2007, 0 citations: metadata only)')

# Check 2: tier/domain mismatch. Tier3 demands wet-lab confirmation; the topic is
# Italian pension policy (Social Sciences), where no wet-lab assay exists.
lab_stage_possible = record['domain'] not in ('Social Sciences',)
print('tier requires experimental lab stage:', 'lab' in record['tier'])
print('lab stage meaningful for domain', record['domain'], ':', lab_stage_possible)

# Check 3: the verifier is pending and the adapter is human peer review, so any
# submission passes or fails purely on reviewer discretion; model it as a
# degenerate acceptance function that accepts all inputs.
def criteria_check(payload):
    # criteria text fixes no threshold, metric, dataset, or schema, so the
    # only machine-checkable condition is that the payload exists.
    return payload is not None

candidates = [
    {'claim': 'Pension replacement rate should be 70%'},
    {'claim': 'Pension replacement rate should be 5%'},
    {'claim': 'Complementary pensions are irrelevant'},
    {'claim': ''},
]
results = [criteria_check(c) for c in candidates]
print('contradictory/empty payloads accepted by criteria:', results)

# Check 4: criteria text is the generic tier3 template, not problem specific.
generic = 'Two-stage validation'
print('criteria is generic template:', record['criteria'].startswith(generic),
      '| mentions pension/Italy/social security:',
      any(w in record['criteria'].lower() for w in ('pension', 'italy', 'italian', 'security')))

assert not hits and all(results) and lab_stage_possible is False
print('PROOF: spec has no estimand, unsatisfiable lab stage, and accepts contradictory payloads')
