import math

spec = {
    'title': 'Strategizing for grand challenges: economic development and governance traditions in Malaysian local government',
    'domain': 'Social Sciences',
    'field': 'Political Science',
    'subfield': 'Public Administration & Policy',
    'statement': 'Peer-reviewed open frontier (2021, 16 citations) in Political Science > Public Administration & Policy. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20333',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}


def words(s):
    out, cur = [], ''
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


print('=== CHECK 1: statement is title-independent boilerplate ===')
stop = {'for', 'and', 'in', 'of', 'the', 'a'}
title_w = {w for w in words(spec['title']) if w not in stop}
stmt_w = set(words(spec['statement']))
overlap = sorted(title_w & stmt_w)
print('title content words:', len(title_w), '| overlap with statement:', overlap)
print('statement names no research question, variable, case, or outcome:', len(overlap) == 0)

print('\n=== CHECK 2: quantitative acceptance constraints ===')
nums_stmt = [w for w in words(spec['statement']) if w.isdigit()]
nums_crit = [w for w in words(spec['criteria']) if w.isdigit()]
print('numbers in statement (bibliometric metadata only):', nums_stmt)
print('numbers in criteria (thresholds / tolerances / n):', nums_crit)

print('\n=== CHECK 3: tier requires a lab stage that cannot exist for this domain ===')
lab_terms = ['experimental lab', 'lab confirmation', 'in-silico']
hits = [t for t in lab_terms if t in spec['criteria'].lower()]
print('wet-lab / in-silico terms demanded by criteria:', hits)
print('domain/field:', spec['domain'], '/', spec['field'])
print('tier3_hybrid_lab applied to a qualitative governance topic; stage 2 is a disjunction')
print('(lab confirmation OR expert review), so it collapses to unspecified expert opinion.')

print('\n=== CHECK 4: verifier is a placeholder ===')
print('verifier_repo =', spec['verifier_repo'], '| pending:', 'pending' in spec['verifier_repo'])
print('adapter =', spec['adapter'], '-> no executable check, no rubric, no reviewer count, no decision rule')

print('\n=== CHECK 5: verdict depends entirely on the unspecified decision rule ===')
# A null submission (boilerplate, no real content). Each of n reviewers approves
# with probability q, since nothing defines what counts as a pass.
# The spec fixes no n, no quorum, no rubric.


def accept_prob(n, k, q):
    return sum(math.comb(n, i) * q**i * (1 - q)**(n - i) for i in range(k, n + 1))


q = 0.5
n = 5
rules = {
    'any single approval (k=1)': 1,
    'simple majority (k=3)': 3,
    'unanimity (k=5)': 5,
}
rates = {}
for name, k in rules.items():
    rates[name] = accept_prob(n, k, q)
    print(f'{name:28s} P(accept null submission) = {rates[name]:.4f}')
spread = max(rates.values()) - min(rates.values())
print('spread across equally spec-compliant readings:', round(spread, 4))
for nn in (1, 3, 5, 7, 9):
    print(f'  any-approval rule, n={nn}: {accept_prob(nn, 1, q):.4f}')

assert len(overlap) == 0
assert nums_crit == []
assert 'pending' in spec['verifier_repo']
assert spread > 0.9
print('\nRESULT: spec admits no objective pass/fail; the same null submission is accepted')
print('with probability 0.03 to 0.97 depending on an unstated rule, and the lab stage is inapplicable.')
