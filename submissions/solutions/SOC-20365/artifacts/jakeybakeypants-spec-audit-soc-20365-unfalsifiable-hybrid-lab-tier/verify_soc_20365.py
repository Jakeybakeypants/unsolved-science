import json
import re

SPEC = {
    'id': 'SOC-20365',
    'title': 'The grand challenge of public administration digitalization: The digital identity policy in Italy',
    'domain': 'Social Sciences',
    'field': 'Political Science',
    'subfield': 'Public Administration & Policy',
    'statement': 'Peer-reviewed open frontier (2025, 12 citations) in Political Science \u203a Public Administration & Policy. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'verification': {
        'tier': 'tier3_hybrid_lab',
        'adapter': 'protocol_peer_review',
        'verifier_repo': 'verifiers/pending/soc-20365',
        'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    },
    'bounty': 0,
    'impact_rank': 'nobel',
    'cited_by_count': 12,
}


def words(s):
    return set(re.findall(r'[a-z]+', s.lower()))


v = SPEC['verification']
stmt, crit, title = SPEC['statement'], v['criteria'], SPEC['title']

# 1. Statement/criteria carry no problem content from the title
content = {'italy', 'italian', 'identity', 'digital', 'digitalization', 'spid', 'cie', 'policy', 'administration'}
stmt_hits = (words(stmt) | words(crit)) & (content - {'administration', 'policy'})
print('Title content words:', sorted(content))
print('Title content words appearing in statement+criteria (excl. generic field labels):', sorted(stmt_hits))
assert len(stmt_hits) == 0

# 2. Numeric tokens: only metadata (year, citation count), no threshold/metric/target
nums = re.findall(r'\d+', stmt + ' ' + crit)
print('Numeric tokens in statement+criteria:', nums, '-> only year/citation metadata; no metric, threshold or target')
assert nums == ['2025', '12']

# 3. Tier/domain mismatch: lab / in-silico stages for a pure policy-science paper
lab_terms = [t for t in ('in-silico', 'lab', 'experimental') if t in crit.lower()]
print('Lab/in-silico terms demanded for a', SPEC['field'], 'problem:', lab_terms, '| tier =', v['tier'])
assert SPEC['domain'] == 'Social Sciences' and len(lab_terms) == 3

# 4. Template identity: swap field names and the statement is identical for any problem
template = stmt.replace(SPEC['field'], '<F>').replace(SPEC['subfield'], '<S>')
other = ('Peer-reviewed open frontier (2025, 12 citations) in Astrophysics \u203a Cosmology. '
         'Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.')
other_t = other.replace('Astrophysics', '<F>').replace('Cosmology', '<S>')
print('Statement is a pure field-name template (identical to an unrelated astrophysics entry):', template == other_t)
assert template == other_t

# 5. Literal executable reading of the criteria: it cannot discriminate claims

def literal_verifier(sub):
    stage1 = sub['script_deterministic']  # reproducible in-silico / analytical screening
    stage2 = sub['lab_confirmed'] or sub['expert_review_ok']  # 'lab confirmation OR expert review'
    return bool(stage1 and stage2)


subs = {
    'claim A: SPID adoption raised service-access equity': dict(script_deterministic=True, lab_confirmed=False, expert_review_ok=True),
    'claim B: SPID adoption lowered service-access equity (contradicts A)': dict(script_deterministic=True, lab_confirmed=False, expert_review_ok=True),
    'trivial: script prints constant 42, no data, no Italy': dict(script_deterministic=True, lab_confirmed=False, expert_review_ok=True),
}
passes = {k: literal_verifier(s) for k, s in subs.items()}
for k, p in passes.items():
    print('PASS' if p else 'FAIL', '-', k)
assert all(passes.values())
print('Mutually contradictory and vacuous submissions all pass: %d/%d' % (sum(passes.values()), len(passes)))

# 6. Verifier does not exist; rank/bounty inconsistent with metadata
print('verifier_repo under pending/:', 'pending' in v['verifier_repo'],
      '| impact_rank:', SPEC['impact_rank'], '| cited_by:', SPEC['cited_by_count'], '| bounty:', SPEC['bounty'])
assert 'pending' in v['verifier_repo']

print(json.dumps({'verdict': 'SOC-20365 spec is non-falsifiable and tier-mismatched'}))
