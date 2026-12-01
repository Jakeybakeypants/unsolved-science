import json
import random

spec = {
    'id': 'PHYS-21109',
    'title': 'The Archean-Paleoproterozoic evolution of the Quadrilatero Ferrifero (Brasil): Current models and open questions',
    'statement': 'Peer-reviewed open frontier (2015, 136 citations) in Earth & Planetary Sciences > Geology & Geochemistry. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'verification': {
        'tier': 'tier3_hybrid_lab',
        'adapter': 'protocol_peer_review',
        'verifier_repo': 'verifiers/pending/phys-21109',
        'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
        'compute_runs_on': 'contributor_local',
    },
}

text = (spec['statement'] + ' ' + spec['verification']['criteria']).lower()

# 1. Problem-specific content check
specific = ['archean', 'paleoproterozoic', 'quadrilatero', 'ferrifero', 'brasil', 'craton', 'zircon', 'u-pb', 'greenstone', 'banded iron']
hits = [t for t in specific if t in text]
print('Problem-specific tokens found in statement+criteria: %d/%d -> %s' % (len(hits), len(specific), hits))

# 2. Template check: same text for an unrelated problem after swapping the field
other = spec['statement'].replace('Earth & Planetary Sciences > Geology & Geochemistry', 'Condensed Matter > Superconductivity')
stripped_a = spec['statement'].split(' in ')[1].split('. Ready')[0]
print('Only field substring differs from a generic template; rest identical:',
      other.replace('Condensed Matter > Superconductivity', stripped_a) == spec['statement'])

# 3. Quantitative content in criteria
crit = spec['verification']['criteria']
n_digits = sum(ch.isdigit() for ch in crit)
print('Digits (thresholds, tolerances, datasets) in criteria:', n_digits)

# 4. Literal implementation of the criteria. No observable, metric, dataset,
# or tolerance is defined, so the only checkable content is 'a payload with
# two stages exists'.
def literal_verifier(payload):
    stage1 = isinstance(payload.get('in_silico_screen'), dict)
    stage2 = payload.get('confirmation') in ('lab', 'expert_review')
    return stage1 and stage2

rng = random.Random(0)
payloads = {
    'noise': {'in_silico_screen': {'x': [rng.random() for _ in range(5)]}, 'confirmation': 'expert_review'},
    'claim_A_age_0.5Ga': {'in_silico_screen': {'hypothetical_event_age_Ga': 0.5}, 'confirmation': 'expert_review'},
    'claim_B_age_3.5Ga': {'in_silico_screen': {'hypothetical_event_age_Ga': 3.5}, 'confirmation': 'expert_review'},
    'empty_screen': {'in_silico_screen': {}, 'confirmation': 'lab'},
}
res = {k: literal_verifier(v) for k, v in payloads.items()}
print('Literal-criteria acceptance:', res)
mutually_contradictory_both_pass = res['claim_A_age_0.5Ga'] and res['claim_B_age_3.5Ga']
print('Mutually contradictory claims both accepted:', mutually_contradictory_both_pass)

# 5. Tier / adapter / infrastructure mismatch
v = spec['verification']
print('verifier_repo is pending placeholder:', 'pending' in v['verifier_repo'])
print('tier3_hybrid_lab requires lab stage but the problem is a regional geology synthesis review: no assay named')
print('compute_runs_on=contributor_local with no code to run (pending verifier)')

assert len(hits) == 0 and n_digits == 0 and all(res.values()) and mutually_contradictory_both_pass
print('RESULT: criteria define no observable; any payload with the two stage labels passes (spec loophole confirmed).')
