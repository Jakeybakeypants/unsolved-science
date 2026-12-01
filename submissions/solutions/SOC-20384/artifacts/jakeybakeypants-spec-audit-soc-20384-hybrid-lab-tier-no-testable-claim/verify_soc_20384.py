import random

SPEC = {
    'id': 'SOC-20384',
    'title': 'Putting Space in Place. Multimodal Translation of the Grand Challenge of Regional Smart Specialization from Policy to Cross-sector Partnerships',
    'domain': 'Social Sciences',
    'subfield': 'Public Administration & Policy',
    'statement': 'Peer-reviewed open frontier (2023, 10 citations) in Political Science > Public Administration & Policy. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.',
    'tier': 'tier3_hybrid_lab',
    'adapter': 'protocol_peer_review',
    'verifier_repo': 'verifiers/pending/soc-20384',
    'criteria': 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.',
}


def words(text):
    out = set()
    for w in text.lower().replace('-', ' ').split():
        w = ''.join(ch for ch in w if ch.isalpha())
        if len(w) >= 5:
            out.add(w)
    return out


# ---- Check 1: the statement/criteria carry no content from the title ----
title_words = words(SPEC['title'])
spec_words = words(SPEC['statement'] + ' ' + SPEC['criteria'])
overlap = sorted(title_words & spec_words)
print('title content words:', len(title_words))
print('overlap with statement+criteria:', overlap)
assert set(overlap) <= {'policy'}, overlap  # only taxonomy label leaks through

# ---- Check 2: criteria contain no measurable quantity ----
crit = SPEC['criteria'].lower()
metric_terms = ['threshold', 'p-value', 'accuracy', 'error', 'tolerance', 'dataset',
                'seed', 'baseline', 'metric', 'score', 'sample', 'effect size',
                'confidence', 'rubric', 'reviewer', 'quorum', 'indicator']
found = [t for t in metric_terms if t in crit]
digits = sum(ch.isdigit() for ch in crit)
print('metric terms in criteria:', found, '| digits in criteria:', digits)
assert not found and digits == 0

# ---- Check 3: literal formalisation of the criteria is vacuous ----
# Stage 1 'reproducible screening' has no defined predicate; stage 2 is an OR
# where 'expert review' is an undefined, submitter-assertable flag.
def literal_verifier(sub, stage1_predicate):
    s1 = stage1_predicate(sub)
    s2 = bool(sub.get('lab_confirmation')) or bool(sub.get('expert_review'))
    return s1 and s2

predicates = {
    'any_nonnull': lambda s: s.get('analysis') is not None,
    'always_true': lambda s: True,
}
degenerate = [
    {'analysis': '', 'expert_review': True},
    {'analysis': 'Regional smart specialization is both good and bad.', 'expert_review': True},
    {'analysis': 'lorem ipsum', 'expert_review': True},
]
for name, pred in predicates.items():
    res = [literal_verifier(d, pred) for d in degenerate]
    print('stage1 =', name, '-> degenerate submissions accepted:', sum(res), '/', len(res))
    assert all(res)

# Lab stage is impossible for a policy / public-administration claim,
# so the 'or expert review' branch is the only live path (subjective).
print('domain:', SPEC['domain'], '| tier:', SPEC['tier'], '| verifier_repo:', SPEC['verifier_repo'])

# ---- Check 4: verdict is rubric-dependent (non-identifiable) ----
# Two experts, both consistent with the criteria, weight different qualities.
# Same 2000 submissions each seed; Cohen's kappa between them.
def kappa(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(a) / n, sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return (po - pe) / (1 - pe)

kappas = []
for seed in (1, 2, 3, 4, 5):
    rng = random.Random(seed)
    subs = [[rng.random() for _ in range(3)] for _ in range(2000)]  # rigor, novelty, policy relevance
    A = [s[0] > 0.5 for s in subs]   # expert A: methodological rigor
    B = [s[1] > 0.5 for s in subs]   # expert B: novelty
    k = kappa(A, B)
    kappas.append(k)
    print('seed', seed, 'kappa(A,B) = %.3f' % k, '| accept A = %.3f, accept B = %.3f' % (sum(A) / 2000, sum(B) / 2000))
mean_k = sum(kappas) / len(kappas)
print('mean kappa = %.3f' % mean_k)
assert abs(mean_k) < 0.15

print('LOOPHOLE CONFIRMED: SOC-20384 has no testable claim, no measurable acceptance criterion, a lab stage that cannot apply, and an undefined expert-review branch; verdicts are essentially arbitrary (kappa ~ 0 between valid rubrics).')
