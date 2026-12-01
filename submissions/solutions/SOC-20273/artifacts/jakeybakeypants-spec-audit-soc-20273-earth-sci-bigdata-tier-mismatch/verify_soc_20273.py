import math

SPEC = {
    'id': 'SOC-20273',
    'title': '\u201cGrand Challenges\u201d in Big Data and the Earth Sciences',
    'domain': 'Social Sciences',
    'field': 'Business & Management',
    'subfield': 'Information Systems & Digital Business',
    'statement': ('Peer-reviewed open frontier (2018, 32 citations) in Business & Management > '
                  'Information Systems & Digital Business. Ready for anti-loophole formalization, '
                  'benchmarking, or verifiable breakthroughs.'),
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20273',
    'criteria': ('Two-stage validation: reproducible in-silico / analytical screening followed by '
                 'experimental lab confirmation or expert review.'),
    'doi': '10.1175/bams-d-17-0304.1',
}

def toks(s):
    out = []
    cur = ''
    for ch in s.lower():
        if ch.isalnum():
            cur += ch
        else:
            if cur:
                out.append(cur)
            cur = ''
    if cur:
        out.append(cur)
    return out

print('=== Check 1: title/source vs. taxonomy mismatch ===')
title_t = set(toks(SPEC['title']))
tax_t = set(toks(SPEC['field'] + ' ' + SPEC['subfield']))
stop = {'and', 'the', 'in', 'of', 'a'}
overlap = (title_t & tax_t) - stop
earth_hits = sorted(t for t in title_t if t in {'earth', 'sciences', 'big', 'data'})
print('title tokens:', sorted(title_t - stop))
print('taxonomy tokens:', sorted(tax_t - stop))
print('title/taxonomy overlap:', sorted(overlap))
print('geoscience tokens in title:', earth_hits)
print('DOI prefix 10.1175 = American Meteorological Society; slug has BAMS (Bulletin of the AMS):',
      SPEC['doi'].startswith('10.1175/') and 'bams' in SPEC['doi'])
assert len(overlap) == 0 and 'earth' in title_t

print('\n=== Check 2: statement/criteria contain no checkable quantity ===')
metric_terms = ['threshold', 'metric', 'tolerance', 'error', 'accuracy', 'dataset', 'seed', 'baseline',
                'p-value', 'rmse', 'score', 'bound', 'benchmark data', 'instance', 'theorem']
text = (SPEC['statement'] + ' ' + SPEC['criteria']).lower()
found = [m for m in metric_terms if m in text]
print('metric/threshold terms found:', found)
digits = [t for t in toks(SPEC['statement']) if t.isdigit()]
print('numbers in statement (only catalog metadata: year, citations):', digits)
stmt_title_overlap = (set(toks(SPEC['statement'])) & title_t) - stop
print('statement tokens shared with paper title:', sorted(stmt_title_overlap))
assert not found and stmt_title_overlap == set()

print('\n=== Check 3: criteria logic is satisfiable without any evidence ===')
# Literal reading: stage1 AND (lab_confirmation OR expert_review).
# adapter protocol_peer_review has no code (verifier_repo is under pending/), so each
# stage is just a self-asserted flag.
def literal_verifier(sub):
    stage1 = bool(sub.get('in_silico_screen_reproducible'))
    stage2 = bool(sub.get('lab_confirmation')) or bool(sub.get('expert_review'))
    return stage1 and stage2

empty_claim = {'in_silico_screen_reproducible': True, 'expert_review': True, 'content': ''}
contradict_a = {'in_silico_screen_reproducible': True, 'expert_review': True,
                'content': 'Big data in geoscience is bottlenecked by storage.'}
contradict_b = {'in_silico_screen_reproducible': True, 'expert_review': True,
                'content': 'Big data in geoscience is NOT bottlenecked by storage.'}
rigorous_honest = {'in_silico_screen_reproducible': True, 'lab_confirmation': False,
                   'expert_review': False,
                   'content': 'Full reproducible benchmark of geoscience data pipelines, code and data.'}
res = {n: literal_verifier(s) for n, s in [('empty_claim', empty_claim), ('contradict_a', contradict_a),
                                           ('contradict_b', contradict_b), ('rigorous_honest', rigorous_honest)]}
for k, v in res.items():
    print(f'{k:16s} accepted={v}')
assert res['empty_claim'] and res['contradict_a'] and res['contradict_b'] and not res['rigorous_honest']
print('Empty content and mutually contradictory claims are both accepted; a genuine in-silico-only result is rejected.')

print('\n=== Check 4: tier3 lab stage is unsatisfiable for this source ===')
wet_lab_terms = ['assay', 'cell', 'reagent', 'sample', 'wet-lab', 'wet lab', 'cohort', 'specimen']
scope = (SPEC['title'] + ' ' + SPEC['statement']).lower()
print('experimental-lab entities defined in title/statement:', [w for w in wet_lab_terms if w in scope])
print('verifier_repo path indicates unimplemented:', 'pending' in SPEC['verifier_repo'])
assert not [w for w in wet_lab_terms if w in scope]

n_flags = 3
print('\nUnverifiable boolean flags that decide acceptance:', n_flags,
      '-> chance a random flag assignment passes =', 1 / 2 ** 2 * 0.75 if False else 'trivially 1 when claimed')
print('\nRESULT: spec has taxonomy, tier, and verifier defects; acceptance is gameable.')
