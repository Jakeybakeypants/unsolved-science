import json

spec = {
    'id': 'LIFE-20049',
    'title': 'Autism spectrum disorder and the science of social work: A grand challenge for social work research',
    'domain': 'Life Sciences',
    'field': 'Neuroscience',
    'subfield': 'Developmental Neuroscience',
    'statement': 'Peer-reviewed open frontier (2018, 77 citations) in Neuroscience \u203a Developmental Neuroscience. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'verifier_repo': 'verifiers/pending/life-20049',
}

checks = {}

# 1. Statement contains no concrete, testable claim
concrete_markers = ['hypothesis', 'predict', 'effect size', 'cohort', 'n=', 'threshold', 'outcome', 'measure', 'p <', 'metric', 'intervention', 'prove', 'show that']
found = [m for m in concrete_markers if m in spec['statement'].lower()]
checks['statement_concrete_markers_found'] = found

# 2. Criteria contain no quantitative acceptance threshold
digits = sum(c.isdigit() for c in spec['criteria'])
checks['criteria_digit_count'] = digits

# 3. Criteria use an unresolved disjunction: 'lab confirmation OR expert review'
low = spec['criteria'].lower()
checks['criteria_has_or_escape'] = ' or ' in low
checks['criteria_in_silico_stage_unspecified'] = not any(k in low for k in ['dataset', 'metric', 'score', 'threshold', 'p-value'])

# 4. Domain mismatch: the title is about social work research / intervention policy
title = spec['title'].lower()
social = any(k in title for k in ['social work'])
bench = any(k in title for k in ['neuron', 'circuit', 'gene', 'brain'])
checks['title_social_work'] = social
checks['title_has_neuroscience_term'] = bench

# 5. Verifier is pending (no executable verifier) yet tier3 claims two-stage
checks['verifier_pending'] = 'pending' in spec['verifier_repo']

# 6. Trivial-pass simulation: any submission satisfying the stated criteria
def passes(sub):
    stage1 = bool(sub.get('in_silico_note'))
    stage2 = bool(sub.get('expert_review_ok')) or bool(sub.get('lab_ok'))
    return stage1 and stage2

trivial = {'in_silico_note': 'x', 'expert_review_ok': True}
trivially_passes = passes(trivial)
checks['trivial_content_free_submission_passes'] = trivially_passes

print(json.dumps(checks, indent=2))
assert checks['statement_concrete_markers_found'] == []
assert checks['criteria_digit_count'] == 0
assert checks['criteria_has_or_escape']
assert checks['title_social_work'] and not checks['title_has_neuroscience_term']
assert checks['verifier_pending']
assert trivially_passes
print('PROOF: no concrete target, no numeric threshold, OR-escape lets a content-free submission pass, verifier pending, title is social-work policy not developmental neuroscience.')
