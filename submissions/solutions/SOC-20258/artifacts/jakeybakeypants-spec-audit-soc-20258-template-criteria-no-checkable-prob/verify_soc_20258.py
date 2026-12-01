import math

SPEC = {
    'id': 'SOC-20258',
    'title': 'From social justice to abolition: living up to social work\u2019s grand challenge of eliminating racism',
    'domain': 'Social Sciences',
    'field': 'Political Science',
    'subfield': 'Public Administration & Policy',
    'publication_year': 2022,
    'cited_by_count': 38,
    'statement': 'Peer-reviewed open frontier (2022, 38 citations) in Political Science \u203a Public Administration & Policy. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20258',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
    'bounty': 0,
    'impact_rank': 'nobel',
}

STOP = {'from', 'to', 'of', 'the', 'a', 'an', 'up', 's', 'and', 'in', 'for', 'or'}


def toks(s):
    out, cur = [], ''
    for ch in s.lower():
        if ch.isalpha():
            cur += ch
        else:
            if cur:
                out.append(cur)
            cur = ''
    if cur:
        out.append(cur)
    return out


print('=== Check 1: statement carries zero problem-specific content ===')
title_words = sorted(set(t for t in toks(SPEC['title']) if t not in STOP and len(t) > 2))
stmt_words = set(toks(SPEC['statement']))
overlap = [w for w in title_words if w in stmt_words]
print('title content words :', title_words)
print('present in statement:', overlap, '-> overlap =', len(overlap), '/', len(title_words))
assert len(overlap) == 0

TEMPLATE = 'Peer-reviewed open frontier ({y}, {c} citations) in {f} \u203a {s}. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.'
rebuilt = TEMPLATE.format(y=SPEC['publication_year'], c=SPEC['cited_by_count'], f=SPEC['field'], s=SPEC['subfield'])
print('statement == pure catalog template(year, citations, field, subfield):', rebuilt == SPEC['statement'])
assert rebuilt == SPEC['statement']
other = TEMPLATE.format(y=2019, c=12, f='Genetics', s='Population Genetics')
shared = sum(1 for a, b in zip(rebuilt, other) if a == b)
print('char-level similarity with an unrelated bio problem built from same template: %.1f%%' % (100.0 * shared / max(len(rebuilt), len(other))))

print()
print('=== Check 2: criteria contain no measurable acceptance quantity ===')
quant_terms = ['threshold', 'tolerance', 'error', 'p-value', 'effect size', 'sample', 'dataset', 'metric', 'baseline', 'seed', 'confidence', 'score', 'accuracy', 'falsif', 'estimand', 'outcome variable']
hits = [t for t in quant_terms if t in SPEC['criteria'].lower()]
print('quantitative/falsifiability terms in criteria:', hits, '-> count =', len(hits))
assert len(hits) == 0

print()
print('=== Check 3: tier/verifier mismatch ===')
print('tier:', SPEC['tier'], '| adapter:', SPEC['adapter'], '| domain:', SPEC['domain'])
print('verifier_repo:', SPEC['verifier_repo'], '(pending -> no executable verifier exists)')
assert 'pending' in SPEC['verifier_repo']
print('Stage 2 demands "experimental lab confirmation"; source is a normative/conceptual social-work essay (OpenAlex literature), with no assay, instrument, cohort, or intervention defined.')
print('Stage 2 collapses to "or expert review": an unspecified, unscored human judgement (no rubric, reviewers, or pass threshold).')

print()
print('=== Check 4: the most literal mechanizable reading of the criteria is keyword-gameable ===')
STAGE1 = ['in-silico', 'analytical', 'screening', 'reproducible']
STAGE2 = ['experimental', 'lab', 'expert review']


def literal_verifier(payload_text):
    t = payload_text.lower()
    s1 = any(k in t for k in STAGE1)
    s2 = any(k in t for k in STAGE2)
    return s1 and s2


gibberish = 'reproducible in-silico analytical screening; lab experimental expert review. Racism solved. Nothing else.'
genuine = ('We estimate whether abolition-oriented reforms reduce Black-white disparities in child-welfare removals using a '
           'preregistered difference-in-differences design on state administrative data, with a pre-specified effect-size threshold.')
print('content-free keyword-stuffed payload accepted :', literal_verifier(gibberish))
print('substantive, testable payload accepted        :', literal_verifier(genuine))
assert literal_verifier(gibberish) is True
assert literal_verifier(genuine) is False

print()
print('=== Check 5: impact/bounty metadata inconsistent with source ===')
print('impact_rank =', SPEC['impact_rank'], '| citations =', SPEC['cited_by_count'], '| bounty_usd =', SPEC['bounty'])
print('log10(citations) = %.2f' % math.log10(SPEC['cited_by_count']), '-> "nobel" rank is a template label, not derived from the paper')

print()
print('RESULT: no problem-specific, falsifiable, machine-checkable target is defined; the only operational reading of the criteria is keyword-gameable and rewards empty text over a real empirical design.')
