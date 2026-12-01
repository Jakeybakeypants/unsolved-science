import re
import itertools

spec = {
    'id': 'LIFE-20205',
    'title': 'Legionelosis esporádica: un problema sin resolver Legionelose esporádica: um problema não resolvido Sporadic legionellosis: an unsolved problem',
    'subfield': 'Virology & Medical Microbiology',
    'publication_year': 2013,
    'cited_by_count': 2,
    'field': 'Biomedical Sciences',
    'statement': 'Peer-reviewed open frontier (2013, 2 citations) in Biomedical Sciences \u203a Virology & Medical Microbiology. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'verification': {
        'tier': 'tier3_hybrid_lab',
        'adapter': 'protocol_peer_review',
        'verifier_repo': 'verifiers/pending/life-20205',
        'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
        'compute_runs_on': 'contributor_local',
    },
}

print('=== LIFE-20205 spec audit ===')

# 1. Statement is a pure catalog template: it is reconstructed exactly from metadata
template = ('Peer-reviewed open frontier ({y}, {c} citations) in {f} \u203a {s}. '
            'Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.')
rebuilt = template.format(y=spec['publication_year'], c=spec['cited_by_count'],
                          f=spec['field'], s=spec['subfield'])
is_template = rebuilt == spec['statement']
print('1. Statement exactly regenerated from metadata only:', is_template)
assert is_template

# 2. Statement and criteria carry no problem-specific scientific content
terms = ['legionella', 'incidence', 'source', 'sporadic', 'outbreak', 'serogroup',
         'cooling', 'water', 'pneumonia', 'case', 'endpoint', 'threshold']
stmt_hits = [t for t in terms if t in spec['statement'].lower()]
crit_hits = [t for t in terms if t in spec['verification']['criteria'].lower()]
crit_numbers = re.findall(r'\d+(?:\.\d+)?', spec['verification']['criteria'])
print('2. Domain terms in statement:', stmt_hits, '| in criteria:', crit_hits)
print('   Numeric thresholds in criteria:', crit_numbers)
assert not stmt_hits and not crit_hits and not crit_numbers

# 3. Stage-2 disjunction ('lab confirmation OR expert review') voids the 'lab' tier
# pass = stage1 AND (lab OR expert)
rows = []
for s1, lab, exp in itertools.product([0, 1], repeat=3):
    rows.append((s1, lab, exp, int(s1 and (lab or exp))))
passing = [r for r in rows if r[3]]
no_lab_pass = [r for r in passing if r[1] == 0]
print('3. Passing combos (stage1, lab, expert):', [r[:3] for r in passing])
print('   Passing combos with ZERO wet-lab evidence:', [r[:3] for r in no_lab_pass],
      f'({len(no_lab_pass)}/{len(passing)} of passing outcomes)')
assert len(no_lab_pass) >= 1

# 4. Stage 1 slash is ambiguous and has no acceptance rule
s1_text = 'reproducible in-silico / analytical screening'
assert s1_text in spec['verification']['criteria']
print('4. Stage 1 names no model, dataset, metric, seed policy, or pass threshold; '
      'screening of what, against what, is undefined.')

# 5. Verifier does not exist; adapter is human review; execution is on contributor machine
v = spec['verification']
no_machine_verifier = ('pending' in v['verifier_repo']) and v['adapter'] == 'protocol_peer_review' \
    and v['compute_runs_on'] == 'contributor_local'
print('5. Verifier repo pending + human adapter + contributor-local compute:', no_machine_verifier)
assert no_machine_verifier
print('   Stage-1 results are self-reported and unreproducible by the platform.')

# 6. Title is three concatenated translations; subfield/pathogen mismatch
markers = ['Legionelosis', 'Legionelose', 'Sporadic legionellosis']
pos = [spec['title'].find(m) for m in markers]
print('6. Title language segments found at offsets:', pos, '-> 3 copies of the same title')
assert all(p >= 0 for p in pos)
virus_words = [w for w in ['virus', 'viral', 'virion'] if w in spec['title'].lower()]
print('   Virus terms in title:', virus_words,
      '| Legionella is a bacterium but subfield starts with "Virology"')
assert not virus_words

print('\nRESULT: LIFE-20205 has no concrete problem, no endpoint, and no numeric acceptance rule. '
      'The OR clause lets tier3_hybrid_lab pass without any lab data.')
