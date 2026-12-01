import json

spec = {
    'id': 'SOC-20698',
    'title': 'Open questions: Zombie projects, translational research, and the real secret of the inside of the cell',
    'domain': 'Social Sciences',
    'field': 'Business & Management',
    'subfield': 'Entrepreneurship & Innovation',
    'statement': 'Peer-reviewed open frontier (2013, 2 citations) in Business & Management \u203a Entrepreneurship & Innovation. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'verification': {
        'tier': 'tier3_hybrid_lab',
        'adapter': 'protocol_peer_review',
        'verifier_repo': 'verifiers/pending/soc-20698',
        'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
        'compute_runs_on': 'contributor_local',
    },
    'source_url': 'https://doi.org/10.1186/1741-7007-11-97',
}

print('=== 1. Source identifier vs. catalog domain (offline, from the spec only) ===')
doi = spec['source_url'].split('doi.org/')[1]
prefix, suffix = doi.split('/')
parts = suffix.split('-')
issn = parts[0] + '-' + parts[1]
vol, art = int(parts[2]), int(parts[3])
# Well-known public registry facts: 10.1186 = BioMed Central; ISSN 1741-7007 = BMC Biology
KNOWN_PREFIX = {'10.1186': 'BioMed Central'}
KNOWN_ISSN = {'1741-7007': 'BMC Biology (life-science journal)'}
print('DOI', doi, '| prefix', prefix, '->', KNOWN_PREFIX.get(prefix))
print('embedded ISSN', issn, '->', KNOWN_ISSN.get(issn), '| volume', vol, 'article', art)

bio_terms = ['cell', 'translational', 'inside']
biz_terms = ['entrepreneur', 'innovation', 'business', 'management', 'market', 'firm', 'startup', 'venture']
tl = spec['title'].lower()
bio_hits = [t for t in bio_terms if t in tl]
biz_hits_title = [t for t in biz_terms if t in tl]
biz_hits_labels = [t for t in biz_terms if t in (spec['field'] + ' ' + spec['subfield']).lower()]
print('life-science terms in title :', bio_hits)
print('business terms in title     :', biz_hits_title)
print('business terms only in labels:', biz_hits_labels)
mismatch = (issn in KNOWN_ISSN) and len(biz_hits_title) == 0 and len(bio_hits) > 0 and spec['domain'] == 'Social Sciences'
print('domain/source mismatch detected:', mismatch)

print()
print('=== 2. Tier / adapter / criteria mismatch ===')
v = spec['verification']
crit = v['criteria']
stage2 = crit.split('followed by')[1].strip()
alts = [a.strip(' .') for a in stage2.split(' or ')]
print('stage-2 alternatives:', alts)
print('tier name demands a lab:', 'lab' in v['tier'], '| adapter is peer review only:', v['adapter'] == 'protocol_peer_review')
print('verifier_repo is pending placeholder:', 'pending' in v['verifier_repo'])
print('criteria mention any measurable quantity/threshold/dataset:',
      any(ch.isdigit() for ch in crit))

print()
print('=== 3. Statement carries no problem content ===')
stmt_tokens = spec['statement'].lower().replace(',', ' ').replace('.', ' ').split()
title_tokens = set(spec['title'].lower().replace(',', ' ').replace(':', ' ').split())
overlap = [t for t in stmt_tokens if t in title_tokens]
print('statement tokens:', len(stmt_tokens), '| tokens shared with the title:', len(overlap))
print('statement contains a question, target quantity, or acceptance threshold:',
      any(w in stmt_tokens for w in ['whether', 'prove', 'determine', 'estimate', 'threshold', 'minimize', 'maximize']))

print()
print('=== 4. Literal-spec verifier is satisfied by content-free submissions ===')

def literal_verifier(sub):
    # stage 1: any non-empty reproducible in-silico / analytical artifact (nothing else is specified)
    s1 = isinstance(sub, dict) and bool(str(sub.get('analysis', '')).strip())
    # stage 2: 'experimental lab confirmation OR expert review' (flags are unverifiable, no reviewer identity or rubric defined)
    s2 = bool(sub.get('lab_confirmation')) or bool(sub.get('expert_review'))
    return s1 and s2

subs = [
    {'analysis': 'x', 'expert_review': True},
    {'analysis': 'Zombie projects are good for innovation.', 'expert_review': True},
    {'analysis': 'Zombie projects are bad for innovation.', 'expert_review': True},
    {'analysis': 'unrelated text about protein folding', 'lab_confirmation': True},
    {'analysis': '', 'expert_review': True},
]
results = [literal_verifier(s) for s in subs]
for s, r in zip(subs, results):
    print(json.dumps(s), '->', 'PASS' if r else 'FAIL')
contradictory_both_pass = results[1] and results[2]
print('contradictory claims both pass:', contradictory_both_pass)
print('off-topic submission passes:', results[3])
print('only the empty-analysis one fails; no check ever touches the source paper or any ground truth')

assert mismatch and contradictory_both_pass and results[3] and not results[4]
print()
print('RESULT: spec admits content-free / contradictory passes, requires a lab for a non-lab domain, and is mislabeled by domain. Loophole confirmed.')
