import json
import math

spec = {
    'id': 'SOC-20429',
    'title': 'Simul Fortior: The Rise of an Honors Collaborative to Address Grand Challenges',
    'domain': 'Social Sciences',
    'field': 'Education',
    'subfield': 'Higher Education',
    'statement': 'Peer-reviewed open frontier (2023, 6 citations) in Education > Higher Education. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'verifier_repo': 'verifiers/pending/soc-20429',
}

# Check 1: the statement contains no concrete, falsifiable target.
quant_markers = ['prove', 'bound', 'minimi', 'maximi', 'estimate', 'conjecture', 'theorem', 'at least', 'at most', 'p <', 'effect size', 'threshold', 'accuracy', 'rate']
stmt = spec['statement'].lower() + ' ' + spec['title'].lower()
found_markers = [m for m in quant_markers if m in stmt]

# Check 2: criteria demands in-silico screening + lab confirmation, but the domain is education.
crit = spec['criteria'].lower()
needs_lab = 'lab' in crit and 'in-silico' in crit
lab_domains = {'biology', 'chemistry', 'physics', 'materials', 'medicine', 'engineering'}
domain_text = (spec['domain'] + ' ' + spec['field'] + ' ' + spec['subfield']).lower()
domain_is_lab = any(d in domain_text for d in lab_domains)

# Check 3: the verifier is a pending stub, so nothing executable exists.
pending = '/pending/' in spec['verifier_repo']

# Check 4: gaming simulation. Any non-empty text passes a presence-only peer-review adapter
# because the criteria define no rubric, thresholds, reviewer count or acceptance rule.
rubric_terms = ['rubric', 'threshold', 'reviewers', 'score', 'quorum', 'accept if']
rubric_defined = any(t in crit for t in rubric_terms)


def naive_peer_review_adapter(submission_text):
    # Mirrors what the criteria literally specify: a stage-1 screen and a stage-2 review,
    # with no measurable acceptance condition. Presence of text is all that can be checked.
    return bool(submission_text.strip())


submissions = {
    'empty-ish': '   ',
    'vacuous one-liner': 'Honors collaboratives help address grand challenges.',
    'random gibberish': 'qzx lorem ipsum 1234 ' * 3,
    'plausible-looking essay': 'We propose an honors collaborative model and report improved outcomes.',
}
results = {k: naive_peer_review_adapter(v) for k, v in submissions.items()}
accepted_nonsense = results['vacuous one-liner'] and results['random gibberish']

print('Problem:', spec['id'], '|', spec['domain'], '>', spec['subfield'])
print('Quantitative/falsifiable markers in statement+title:', found_markers, '(count=%d)' % len(found_markers))
print('Criteria demand in-silico + lab confirmation:', needs_lab)
print('Domain is a lab science:', domain_is_lab)
print('Verifier is pending stub:', pending)
print('Acceptance rubric defined in criteria:', rubric_defined)
print('Naive adapter outcomes:', json.dumps(results))
print('Vacuous and gibberish submissions both accepted:', accepted_nonsense)

assert len(found_markers) == 0
assert needs_lab and not domain_is_lab
assert pending and not rubric_defined
assert accepted_nonsense
print('PROOF: tier3_hybrid_lab / lab-confirmation criteria are mismatched with an education-policy essay topic, and no concrete target or acceptance rubric exists, so any non-empty text satisfies the literal criteria.')
