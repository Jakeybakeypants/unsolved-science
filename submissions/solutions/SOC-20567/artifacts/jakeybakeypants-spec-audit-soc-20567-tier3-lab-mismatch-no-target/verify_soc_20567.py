import json
import random
import re

spec = {
    'id': 'SOC-20567',
    'title': 'Leaders and the unsolved problems',
    'domain': 'Social Sciences',
    'subfield': 'Strategic Management',
    'statement': 'Peer-reviewed open frontier (1992, 0 citations) in Business & Management > Strategic Management. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20567',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}

# 1. Concrete-target audit: does the statement contain any testable object?
stmt = spec['statement']
numbers = re.findall(r'\d+(?:\.\d+)?', stmt)
non_year = [n for n in numbers if n not in ('1992', '0')]
modal_claim_words = ['prove', 'show', 'determine', 'estimate', 'bound', 'maximize',
                     'minimize', 'predict', 'hypothesis', 'effect', 'greater', 'less',
                     'equal', 'threshold', 'metric', 'dataset', 'measure']
hits = [w for w in modal_claim_words if w in stmt.lower()]
print('statement length:', len(stmt))
print('quantitative tokens besides year/citations:', non_year)
print('claim/metric vocabulary hits:', hits)

# 2. Tier/domain mismatch: tier3 promises wet/lab confirmation for a management essay.
lab_stage = 'experimental lab confirmation' in spec['criteria']
lab_domains = {'Biology', 'Chemistry', 'Physics', 'Medicine', 'Materials'}
print('criteria require lab stage:', lab_stage,
      '| domain is lab-capable:', spec['domain'] in lab_domains)

# 3. Model the criteria as written: stage 1 has no metric, threshold or reference
# output; stage 2 is an 'or expert review' disjunction. Any payload satisfies it.
def stage1_screen(payload):
    # criteria define no observable, tolerance or baseline, so nothing can fail
    return True

def stage2_confirm(payload):
    # 'lab confirmation OR expert review': no reviewer rubric or ground truth given
    return True

def spec_accepts(payload):
    return stage1_screen(payload) and stage2_confirm(payload)

random.seed(0)
payloads = [
    {},
    {'claim': ''},
    {'claim': 'Leaders should be good.'},
    {'claim': 'Leaders should be bad.'},
    {'claim': 'x' * 50},
] + [{'claim': str(random.random())} for _ in range(95)]
accepted = sum(spec_accepts(p) for p in payloads)
print('payloads tested:', len(payloads), 'accepted:', accepted)

# Contradictory claims are both accepted: acceptance is independent of content.
a = spec_accepts({'claim': 'Charismatic leaders improve firm performance.'})
b = spec_accepts({'claim': 'Charismatic leaders harm firm performance.'})
print('contradictory claims both accepted:', a and b)

verifier_is_pending = spec['verifier_repo'].startswith('verifiers/pending')
print('verifier repo pending (no executable check):', verifier_is_pending)

assert not non_year and not hits
assert lab_stage and spec['domain'] not in lab_domains
assert accepted == len(payloads) and a and b and verifier_is_pending
print(json.dumps({'concrete_target': False, 'tier_domain_mismatch': True,
                  'acceptance_rate_of_arbitrary_payloads': accepted / len(payloads)}))
print('PROOF: SOC-20567 spec admits any payload, including contradictory ones, and has no concrete target')
