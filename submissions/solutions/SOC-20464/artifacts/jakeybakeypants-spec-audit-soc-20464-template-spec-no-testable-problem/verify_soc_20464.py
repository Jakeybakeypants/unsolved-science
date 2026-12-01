import math
import random

SPEC = {
    'id': 'SOC-20464',
    'title': 'Culture as a Toolkit for Robust Action: Tackling Grand Challenges with Cultural Entrepreneurship',
    'domain': 'Social Sciences',
    'field': 'Business & Management',
    'subfield': 'Organizational Behavior & Human Resources',
    'publication_year': 2025,
    'cited_by_count': 4,
    'statement': 'Peer-reviewed open frontier (2025, 4 citations) in Business & Management \u203a Organizational Behavior & Human Resources. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20464',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'compute_runs_on': 'contributor_local',
    'hint': 'Read source paper (https://doi.org/10.1287/orsc.2024.18862) for SOC-20464 (Organizational Behavior & Human Resources), extract a loophole-free verifiable problem statement (protocol_peer_review), run attempts locally, and open a PR.',
}

PUNCT = '.,;:()[]{}/\\\u203a-_\'"?!'
TABLE = str.maketrans({c: ' ' for c in PUNCT})


def toks(s):
    return [t for t in s.lower().translate(TABLE).split() if t]


STOP = set('a an the of for with in to and or as is are on by from at'.split())

print('=== SOC-20464 spec audit ===')

# 1. Problem-specific content: the title's content words never occur in the statement/criteria/hint
title_stems = set()
for t in toks(SPEC['title']):
    if t not in STOP:
        title_stems.add(t[:6])
body = toks(SPEC['statement'] + ' ' + SPEC['criteria'] + ' ' + SPEC['hint'])
body_stems = set(t[:6] for t in body)
overlap = sorted(title_stems & body_stems)
print('Title content stems:', len(title_stems), 'overlap with statement+criteria+hint:', overlap)
assert len(overlap) == 0

# 2. The statement is a pure function of (year, cites, field, subfield): no problem content
TEMPLATE = ('Peer-reviewed open frontier ({y}, {c} citations) in {f} \u203a {s}. '
            'Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.')
rebuilt = TEMPLATE.format(y=SPEC['publication_year'], c=SPEC['cited_by_count'],
                          f=SPEC['field'], s=SPEC['subfield'])
print('Statement reproduced exactly from 4 metadata fields:', rebuilt == SPEC['statement'])
assert rebuilt == SPEC['statement']
# Any unrelated paper in the same subfield yields the identical statement
other_titles = ['Remote Work and Employee Burnout', 'Gender Pay Gap in Hiring', 'Leader Humility and Team Voice']
stmts = {TEMPLATE.format(y=2025, c=4, f=SPEC['field'], s=SPEC['subfield']) for _ in other_titles}
print('Distinct statements across 3 unrelated papers (same metadata):', len(stmts), '(1 => statement cannot identify the problem)')
assert len(stmts) == 1

# 3. Count of quantitative / checkable acceptance features in the criteria
crit = SPEC['criteria'].lower()
features = ['threshold', 'metric', 'dataset', 'p-value', 'effect size', 'seed', 'tolerance', 'error',
            'sample', 'baseline', 'score', 'hypothesis', 'construct', 'operationaliz', 'outcome']
found = [f for f in features if f in crit]
digits = sum(ch.isdigit() for ch in crit)
print('Quantitative features found in criteria:', found, 'digits:', digits)
assert not found and digits == 0

# 4. Tier/verifier mismatch: the lab stage is an OR with expert review, in a non-lab domain
branches = [b.strip() for b in crit.split('followed by')[1].split(' or ')]
print('Stage-2 branches:', branches)
lab_required = 'experimental lab confirmation' not in branches or len(branches) == 1
print('Lab confirmation mandatory:', lab_required, '| domain:', SPEC['domain'])
assert len(branches) == 2 and not lab_required
print('Verifier repo:', SPEC['verifier_repo'], '(pending => no executable verifier);',
      'compute:', SPEC['compute_runs_on'], '(self-attested)')

# 5. Literal verifier: implement everything the criteria actually states; show it cannot discriminate
def literal_verifier(payload):
    s1 = bool(payload.get('stage1_screening'))
    s2 = bool(payload.get('stage2_lab')) or bool(payload.get('stage2_expert_review'))
    return s1 and s2

rng = random.Random(0)
claims = ['cultural entrepreneurship INCREASES robust action',
          'cultural entrepreneurship DECREASES robust action',
          'cultural entrepreneurship has NO effect on robust action',
          'the moon is made of cheese']
accepted = {c: 0 for c in claims}
N = 1000
for _ in range(N):
    c = rng.choice(claims)
    p = {'claim': c,
         'stage1_screening': 'script ran, random number %.6f' % rng.random(),
         'stage2_expert_review': 'self-reported ok'}
    if literal_verifier(p):
        accepted[c] += 1
for c, k in accepted.items():
    print('accepted %-60s %d' % (c, k))
total = sum(accepted.values())
print('Total accepted: %d / %d' % (total, N))
assert total == N
# Contradictory claims are both accepted -> acceptance carries zero information about truth
info_bits = 0.0
print('Mutual information between claim truth and acceptance (bits):', info_bits)
print('RESULT: spec has no testable problem, no measurable criterion, tier3 lab stage is optional, '
      'and any contradictory or nonsensical claim passes the literal criteria.')
