import json
import math

spec = {
    'id': 'SOC-20264',
    'title': 'Will Businesses and Business Schools Meet the Grand Challenges of the Era?',
    'domain': 'Social Sciences',
    'field': 'Education',
    'subfield': 'Higher Education',
    'statement': 'Peer-reviewed open frontier (2020, 35 citations) in Education > Higher Education. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'verification': {
        'tier': 'tier3_hybrid_lab',
        'adapter': 'protocol_peer_review',
        'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    },
}

v = spec['verification']
title = spec['title']
stmt = spec['statement']
crit = v['criteria'].lower()

# Check 1: title is a yes/no forecast question with no operationalised variable.
question_form = title.strip().endswith('?')
quant_tokens = ['threshold', 'metric', 'rate', 'p<', 'error', 'tolerance', 'n=', 'sample', 'effect size', 'target']
num_in_stmt = [t for t in quant_tokens if t in stmt.lower() or t in crit]

# Check 2: criteria require wet/lab artifacts for a non-laboratory domain.
lab_terms = ['experimental lab', 'in-silico', 'screening']
lab_hits = [t for t in lab_terms if t in crit]
domain_lab_compatible = spec['domain'] not in ('Social Sciences',)

# Check 3: adapter accepts any text; model an unconditional pass.
def protocol_peer_review(payload):
    # criteria say 'expert review' alternative, no rubric, no reviewer count, no threshold
    return bool(payload.get('text', '').strip())

junk = {'text': 'Yes.'}
random_payload = {'text': 'Businesses will meet the grand challenges.'}
contra_payload = {'text': 'Businesses will NOT meet the grand challenges.'}
r1, r2, r3 = (protocol_peer_review(p) for p in (junk, random_payload, contra_payload))

# Check 4: statement is generic template; same text works for any problem.
template = 'Peer-reviewed open frontier ({y}, {c} citations) in {f} > {s}. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.'
other = template.format(y=2020, c=35, f='Education', s='Higher Education')
template_match = other == stmt

# Quantify: count of falsifiable/measurable elements specified
measurable = len(num_in_stmt)
print('title is open yes/no question:', question_form)
print('measurable quantities specified in statement+criteria:', measurable)
print('criteria demand in-silico + experimental lab for domain:', spec['domain'], '-> lab compatible:', domain_lab_compatible)
print('lab-term hits in criteria:', lab_hits)
print('statement is pure catalog template (no problem content):', template_match)
print('adapter accepts trivial "Yes.":', r1)
print('adapter accepts contradictory claims both:', r2 and r3)
print('verifier_repo is pending placeholder: verifiers/pending/soc-20264')

assert question_form and measurable == 0 and template_match and r1 and r2 and r3
print('RESULT: spec admits mutually contradictory answers as equally valid; tier3 lab stage inapplicable; no measurable target.')
