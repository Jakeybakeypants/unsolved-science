import json
import random

spec = {
    'title': 'Open Questions in Law and AI Safety: An Emerging Research Agenda',
    'domain': 'Social Sciences',
    'field': 'Law',
    'subfield': 'Intellectual Property Law',
    'statement': 'Peer-reviewed open frontier (2024, 0 citations) in Law > Intellectual Property Law. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'verifier_repo': 'verifiers/pending/soc-20779',
}

# 1. Title vs subfield mismatch
ip_terms = {'intellectual', 'property', 'copyright', 'patent', 'trademark', 'license', 'licensing', 'trade', 'secret', 'ip'}
title_tokens = [t.strip(':,.').lower() for t in spec['title'].split()]
ip_hits = [t for t in title_tokens if t in ip_terms]
safety_hits = [t for t in title_tokens if t in {'ai', 'safety'}]
print('title tokens:', title_tokens)
print('IP-law terms in title:', len(ip_hits), '| AI-safety terms in title:', len(safety_hits))
assert len(ip_hits) == 0 and len(safety_hits) == 2

# 2. Statement has no concrete problem
concrete_markers = ['prove', 'determine', 'find', 'show that', 'whether', 'bound', 'estimate', 'compute', 'minimi', 'maximi', '?']
marker_hits = [m for m in concrete_markers if m in spec['statement'].lower()]
print('concrete-problem markers in statement:', len(marker_hits))
assert len(marker_hits) == 0

# 3. Tier requires stage types that do not exist for this domain
crit = spec['criteria'].lower()
stage_terms = ['in-silico', 'analytical screening', 'experimental lab confirmation', 'expert review']
required = [s for s in stage_terms if s in crit]
wetlab_possible = spec['domain'] not in ('Social Sciences',) and spec['field'] != 'Law'
print('stage terms required by criteria:', required)
print('wet-lab confirmation physically possible for Law/IP:', wetlab_possible)
assert 'experimental lab confirmation' in required and not wetlab_possible

# 4. The 'or expert review' disjunction makes stage 2 an unspecified subjective gate
print('criteria contains disjunction lab OR expert review:', ' or expert review' in crit)
assert ' or expert review' in crit

# 5. No machine verifier: the only checkable constraints are none.
# Any payload satisfies every machine-checkable constraint, so acceptance depends only on reviewers.
def machine_checks(payload):
    return []  # no schema, no metric, no threshold is defined in the spec

random.seed(0)
N = 1000
passed = 0
for _ in range(N):
    junk = {'text': ''.join(random.choice('abc xyz') for _ in range(random.randint(0, 50))),
            'num': random.random()}
    if all(machine_checks(junk)):
        passed += 1
print('verifier_repo:', spec['verifier_repo'], '(pending)')
print('random junk payloads passing machine checks: %d/%d (%.1f%%)' % (passed, N, 100.0 * passed / N))
assert passed == N
print('RESULT: tier/adapter/criteria are a generic template; no identifiable problem, no objective metric, and a lab stage that cannot apply to a law agenda.')
