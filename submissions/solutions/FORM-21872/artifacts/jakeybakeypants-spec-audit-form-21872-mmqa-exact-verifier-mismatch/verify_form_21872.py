import string
from fractions import Fraction

ARTICLES = {'a', 'an', 'the'}


def norm(s):
    s = s.lower()
    s = ''.join(c for c in s if c not in string.punctuation)
    return ' '.join(w for w in s.split() if w not in ARTICLES)


def strict_em(p, g):
    return Fraction(int(p == g))


def norm_em(p, g):
    return Fraction(int(norm(p) == norm(g)))


def f1(p, g):
    a = norm(p).split()
    b = norm(g).split()
    pool = list(b)
    common = 0
    for w in a:
        if w in pool:
            pool.remove(w)
            common += 1
    if common == 0:
        return Fraction(0)
    pr = Fraction(common, len(a))
    rc = Fraction(common, len(b))
    return 2 * pr * rc / (pr + rc)


def score(metric, preds, golds):
    return sum(metric(p, g) for p, g in zip(preds, golds)) / len(golds)


def exact_verifier(claim, metric, model, dataset):
    # Models what an exact_numeric_verifier can do: recompute a rational score and require equality.
    preds = [model(q) for q, _ in dataset]
    golds = [g for _, g in dataset]
    return score(metric, preds, golds) == claim


print('=== 1. Same predictions, three different exact-arithmetic scores (metric undefined in spec) ===')
gold = ['The Eiffel Tower', 'Albert Einstein', 'a red apple', '42', 'Mount Everest', 'blue whale']
pred = ['Eiffel Tower', 'albert einstein.', 'red apple', '42 apples', 'Mount Everest', 'the blue whale']
s_strict = score(strict_em, pred, gold)
s_norm = score(norm_em, pred, gold)
s_f1 = score(f1, pred, gold)
print('strict EM      =', s_strict, float(s_strict))
print('normalized EM  =', s_norm, float(s_norm))
print('token F1       =', s_f1, float(s_f1))
assert len({s_strict, s_norm, s_f1}) == 3

print()
print('=== 2. Contributor-chosen eval set + memorizing lookup model gets a perfect exact score ===')
contrib_set = [('Q%d' % i, 'A%d' % i) for i in range(20)]
table = dict(contrib_set)


def memorizer(q):
    return table.get(q, '')


ok = exact_verifier(Fraction(1), strict_em, memorizer, contrib_set)
print('verifier accepts claim accuracy == 1 on contributor-supplied set:', ok)
assert ok
held = [('H%d' % i, 'B%d' % i) for i in range(20)]
held_score = score(strict_em, [memorizer(q) for q, _ in held], [g for _, g in held])
print('same model on held-out questions:', held_score)
assert held_score == 0

one_item = [('What is shown in the image?', 'cat')]
lookup = {'What is shown in the image?': 'cat'}
ok1 = exact_verifier(Fraction(1), strict_em, lambda q: lookup.get(q, ''), one_item)
print('1-item dataset trivial perfect score accepted:', ok1)
assert ok1

print()
print('=== 3. Prompt-enhancement leaks gold answer; exact verifier cannot detect it ===')


def enhance(question, gold_answer):
    return question + ' Hint: ' + gold_answer


def echo_model(prompt):
    return prompt.split('Hint: ')[-1]


preds = [echo_model(enhance(q, g)) for q, g in held]
leak = score(strict_em, preds, [g for _, g in held])
print('held-out accuracy with leaked-gold prompt:', leak)
assert leak == 1

print()
print('RESULT: the tier1_formal / exact_numeric_verifier spec has no dataset, metric, split, baseline,')
print('threshold, or input-isolation constraint, so exact arithmetic certifies arbitrary empirical claims.')
