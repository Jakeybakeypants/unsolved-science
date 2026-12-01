import json

SPEC = json.loads('''{
 "id": "HLTH-20538",
 "title": "Long-Term Oxygen Therapy in COPD: evidences and open questions of current indications",
 "publication_year": 2016,
 "cited_by_count": 19,
 "statement": "Peer-reviewed open frontier (2016, 19 citations) in Medicine & Clinical Sciences > Pulmonary & Critical Care. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
 "verification": {"tier": "tier3_hybrid_lab", "adapter": "protocol_peer_review", "verifier_repo": "verifiers/pending/hlth-20538", "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.", "compute_runs_on": "contributor_local"},
 "sources": [{"url": "https://doi.org/10.4081/monaldi.2010.311"}]
}''')

print('=== 1. Metadata inconsistency: source DOI year vs publication_year ===')
doi = SPEC['sources'][0]['url'].split('doi.org/')[1]
doi_year = int(doi.split('.')[2])
print('DOI:', doi, '-> embedded year', doi_year, '| catalog publication_year', SPEC['publication_year'])
print('year gap:', SPEC['publication_year'] - doi_year)
assert SPEC['publication_year'] - doi_year == 6

def numeric_tokens(text):
    for ch in ',()/;:':
        text = text.replace(ch, ' ')
    return [t for t in text.split() if any(c.isdigit() for c in t)]

print('\n=== 2. No quantitative acceptance content ===')
st_nums = numeric_tokens(SPEC['statement'])
cr_nums = numeric_tokens(SPEC['verification']['criteria'])
print('numeric tokens in statement :', st_nums, '(bibliometric only)')
print('numeric tokens in criteria  :', cr_nums)
assert cr_nums == []
assert set(st_nums) == {'2016', '19'}

print('\n=== 3. Criteria-derived checker is satisfied by contradictory claims ===')
crit = SPEC['verification']['criteria'].lower()
stage1_required = 'in-silico' in crit or 'analytical' in crit
stage2_alternatives = ['experimental lab confirmation', 'expert review']
assert all(a in crit for a in stage2_alternatives)
assert ' or ' in crit.split('followed by')[1]

def passes(sub):
    s1 = sub['screening'] != ''
    s2 = sub['lab_confirmation'] or sub['expert_review']
    return s1 and s2

A = {'claim': 'LTOT improves survival for COPD with PaO2 56-59 mmHg', 'screening': 'analytical sketch', 'lab_confirmation': False, 'expert_review': True}
B = {'claim': 'LTOT gives NO benefit for PaO2 56-59 mmHg', 'screening': 'analytical sketch', 'lab_confirmation': False, 'expert_review': True}
print('A:', A['claim'], '->', passes(A))
print('B:', B['claim'], '->', passes(B))
assert passes(A) and passes(B)
print('Contradictory claims both pass; no wet-lab data needed -> tier3 collapses to opinion.')

print('\n=== 4. Verifier does not exist / unauditable ===')
v = SPEC['verification']
print('verifier_repo:', v['verifier_repo'], '| adapter:', v['adapter'], '| compute:', v['compute_runs_on'])
assert 'pending' in v['verifier_repo']
assert v['adapter'] == 'protocol_peer_review'

print('\nRESULT: spec has no testable target, no threshold, no machine verifier; the OR-clause defeats the lab stage; year metadata contradicts the cited source.')
