import json

# Catalog record fields for HLTH-20666 (copied from the problem spec)
spec = {
    'title': 'Präventive Therapie bei tuberöser Sklerose: Konzepte, Evidenz und offene Fragen',
    'statement': 'Peer-reviewed open frontier (2026, 1 citations) in Medicine & Clinical Sciences › Neurology & Neurosurgery. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'verifier_repo': 'verifiers/pending/hlth-20666',
    'compute_runs_on': 'contributor_local',
}

# Check 1: does the statement contain any concrete, checkable target?
concrete_markers = ['endpoint', 'hazard', 'sample size', 'cohort', 'seizure', 'everolimus',
                    'vigabatrin', 'mTOR', 'TSC1', 'TSC2', 'threshold', 'p <', 'p<', 'ratio',
                    'incidence', 'months', 'trial', 'dose', '%']
text = (spec['statement'] + ' ' + spec['criteria']).lower()
found = [m for m in concrete_markers if m.lower() in text]
print('concrete clinical/quantitative markers found in statement+criteria:', found)

# Check 2: the statement is the generic catalog template (no problem-specific content)
title_words = set(w.strip('.,:').lower() for w in spec['title'].split())
stmt_words = set(w.strip('.,:').lower() for w in spec['statement'].split())
print('title words appearing in statement:', sorted(title_words & stmt_words))

# Check 3: the verifier is a pending placeholder and the adapter is human review
print('verifier_repo is pending placeholder:', 'pending' in spec['verifier_repo'])
print('adapter is human peer review, not a machine check:', spec['adapter'] == 'protocol_peer_review')

# Check 4: gaming demo. Any text passes a criteria-based check that has no measurable acceptance rule.
def criteria_check(submission_text):
    # The only machine-checkable content in the criteria: mentions of two stages.
    t = submission_text.lower()
    return ('in-silico' in t or 'analytical' in t) and ('expert review' in t or 'lab' in t)

vacuous = 'In-silico analytical screening done; expert review pending. Preventive therapy is promising.'
contradict = 'In-silico screening says preventive therapy is useless; lab and expert review agree it harms patients.'
print('vacuous submission passes:', criteria_check(vacuous))
print('contradictory submission also passes:', criteria_check(contradict))

assert not found, 'unexpected concrete markers'
assert criteria_check(vacuous) and criteria_check(contradict)
print('RESULT: no concrete target, no effect-size/endpoint/accept rule; criteria cannot separate opposite conclusions.')
print(json.dumps({'concrete_markers': len(found), 'title_overlap': len(title_words & stmt_words)}))
