import math
from collections import Counter

# Verification block copied from the SOC-20693 catalog entry
SPEC = {
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}


def cohen_kappa(a, b):
    n = len(a)
    po = sum(1 for x, y in zip(a, b) if x == y) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    k = (po - pe) / (1 - pe) if pe < 1 else 0.0
    return po, k


print('=== Check 1: criteria text defines no metric, threshold, dataset or codebook ===')
crit = SPEC['criteria'].lower()
has_digit = any(ch.isdigit() for ch in crit)
needed = ['kappa', 'agreement', 'reliab', 'codebook', 'dataset', 'threshold', 'sample', 'category', 'questionnaire', 'respondent']
missing = [w for w in needed if w not in crit]
print('numeric threshold present in criteria:', has_digit)
print('required terms absent from criteria:', missing)
assert not has_digit and len(missing) == len(needed)

print()
print('=== Check 2: tier/verifier mismatch ===')
print('tier =', SPEC['tier'], '| adapter =', SPEC['adapter'])
print('Source work is a content analysis of free-text answers by first-year students.')
print('There is no in-silico screen and no wet-lab assay to confirm; stage 1 and stage 2 are undefined.')
print('The only reachable branch is the open-ended phrase "expert review", which has no pass/fail rule.')

print()
print('=== Check 3: the headline result (top reason) depends on the unspecified codebook ===')
# Synthetic corpus of 100 coded complaint answers with four fine-grained themes
fine = Counter({'teachers': 28, 'classmates': 26, 'schedule': 24, 'workload': 22})
assert sum(fine.values()) == 100

codebooks = {
    'A_fine': {'teachers': 'teachers', 'classmates': 'classmates', 'schedule': 'schedule', 'workload': 'workload'},
    'B_social_vs_academic': {'teachers': 'people', 'classmates': 'people', 'schedule': 'study_org', 'workload': 'study_org'},
    'C_university_vs_peers': {'teachers': 'university', 'schedule': 'university', 'workload': 'university', 'classmates': 'peers'},
}
tops = {}
for name, mapping in codebooks.items():
    agg = Counter()
    for theme, cnt in fine.items():
        agg[mapping[theme]] += cnt
    top, cnt = agg.most_common(1)[0]
    tops[name] = (top, cnt)
    print(name, dict(agg), '-> top reason:', top, cnt, 'percent')
distinct = {v[0] for v in tops.values()}
print('distinct top-1 answers from three equally defensible codebooks on identical data:', len(distinct))
assert len(distinct) == 3

print()
print('=== Check 4: trivial coder games raw percent agreement ===')
# 100 answers, 12 mention a rarer theme (for example housing)
gold = ['housing'] * 12 + ['other'] * 88
trivial = ['other'] * 100
po, k = cohen_kappa(gold, trivial)
print('trivial constant coder: raw agreement = %.2f, Cohen kappa = %.3f' % (po, k))
assert po >= 0.88 and abs(k) < 1e-12
print('Any reviewer rule such as agreement >= 0.80 (unspecified in the spec) is passed by a coder that identifies zero themes.')

print()
print('=== Check 5: arbitrary, unreplicable accept/reject ===')
# With no defined statistic, two reviewers can accept/reject the same submission by choosing a different summary
summaries = {name: tops[name][1] / 100 for name in tops}
print('top-reason share by codebook:', summaries)
print('range of the headline share: %.2f to %.2f' % (min(summaries.values()), max(summaries.values())))
assert max(summaries.values()) - min(summaries.values()) > 0.4

print()
print('CONFIRMED: SOC-20693 has no identifiable target quantity, no metric/threshold, a lab stage that does not apply, and verdicts that depend on arbitrary codebook choices.')
