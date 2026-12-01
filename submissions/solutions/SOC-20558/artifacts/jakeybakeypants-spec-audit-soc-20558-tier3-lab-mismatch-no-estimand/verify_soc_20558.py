import math

# Pure standard library on purpose: the previous attempt failed on a missing numpy.

SPEC = {
    'title': 'Duale Berufsausbildung: Ungeloeste Probleme trotz Entspannung',
    'domain': 'Social Sciences',
    'field': 'Education',
    'statement': ('Peer-reviewed open frontier (2009, 0 citations) in Education > Educational Policy & Leadership. '
                  'Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.'),
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'criteria': ('Two-stage validation: reproducible in-silico / analytical screening followed by '
                 'experimental lab confirmation or expert review.'),
}

print('=== PART 1: the spec contains no checkable quantity ===')
text = SPEC['statement'] + ' ' + SPEC['criteria']
digits = [c for c in text if c.isdigit()]
# The only digits are the publication year and the citation count, neither of which is an estimand.
print('digits found in statement+criteria:', ''.join(digits), '(year 2009 and citation count 0 only)')
for w in ['threshold', 'tolerance', 'metric', 'dataset', 'estimand', 'ANR', 'apprentice', 'Ausbildung', 'rate', 'p-value']:
    print('  mentions %-11s: %s' % (w, w.lower() in text.lower()))
assert 'apprentice' not in text.lower() and 'ausbildungs' not in text.lower()
print('The title names a German dual-training topic, but statement and criteria define no variable, dataset or acceptance rule.')
print('Tier/domain mismatch: tier=%s, domain=%s, and the criteria demand wet-lab confirmation for an education-policy question.' % (SPEC['tier'], SPEC['domain']))

print()
print('=== PART 2: a verifier that implements the criteria text accepts any claim ===')

def criteria_verifier(claim):
    # Literal reading: stage 1 = a screen was 'run'; stage 2 = 'lab confirmation OR expert review'.
    # The spec gives no operational definition for either stage.
    stage1 = bool(claim.get('in_silico_or_analytical_screen'))
    stage2 = bool(claim.get('lab_confirmation')) or bool(claim.get('expert_review'))
    return stage1 and stage2

claims = [
    {'name': 'A: shortage persists', 'assertion': 'apprenticeship shortage persists',
     'in_silico_or_analytical_screen': True, 'expert_review': True},
    {'name': 'B: shortage solved', 'assertion': 'apprenticeship shortage is over',
     'in_silico_or_analytical_screen': True, 'expert_review': True},
    {'name': 'C: empty claim', 'assertion': '', 'in_silico_or_analytical_screen': True, 'expert_review': True},
]
for c in claims:
    print('  %-24s -> accepted=%s' % (c['name'], criteria_verifier(c)))
assert all(criteria_verifier(c) for c in claims)
print('Contradictory and empty claims all pass. The OR in stage 2 removes the lab requirement, and nothing ties acceptance to content.')

print()
print('=== PART 3: the undefined estimand allows metric gaming (SYNTHETIC illustrative numbers) ===')
# Stylised apprenticeship market. 'Relaxation' (Entspannung) is not defined, so a submitter can pick the definition.
contracts = 500        # new training contracts
unfilled = 40          # registered places left unfilled
unplaced = 20          # registered applicants still without any placement

def anr(alt_still_seeking):
    supply = contracts + unfilled
    demand_traditional = contracts + unplaced
    demand_extended = demand_traditional + alt_still_seeking
    return 100.0 * supply / demand_traditional, 100.0 * supply / demand_extended

for alt in [0, 10, 20, 21, 50, 90]:
    trad, ext = anr(alt)
    print('  alt-seekers=%3d  traditional ANR=%6.2f (%s)   extended ANR=%6.2f (%s)' % (
        alt, trad, 'relaxed' if trad >= 100 else 'shortage',
        ext, 'relaxed' if ext >= 100 else 'shortage'))

trad, ext = anr(90)
assert trad > 100 > ext
flip = (contracts + unfilled) - (contracts + unplaced)
print('Verdict flips from relaxed to shortage once alternative-seekers exceed %d, on identical market data.' % flip)
print('So a claim of relaxation and a claim of unsolved shortage are both defensible and both pass Part 2 (trad=%.1f, ext=%.1f).' % (trad, ext))

print()
print('RESULT: no estimand, no data source, no threshold, tier mismatch (lab confirmation for a policy topic), and a pass-all review gate.')
