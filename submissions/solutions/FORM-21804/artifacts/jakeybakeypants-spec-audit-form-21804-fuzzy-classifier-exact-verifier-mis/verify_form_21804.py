from fractions import Fraction

# FORM-21804 audit: the source is a *review* of interpretable fuzzy rule-based
# classifiers (accuracy vs. interpretability trade-off). The catalog nonetheless
# assigns tier1_formal / exact_numeric_verifier ('zero approximation') with no
# dataset, no interpretability metric, and no threshold. We show that an exact
# verifier accepts degenerate submissions, and that the winner flips with the
# (unspecified) metric.

def tri(x, c, w=Fraction(1)):
    d = abs(Fraction(x) - Fraction(c)) / w
    return max(Fraction(0), 1 - d)

def strength(rule, p):
    s = Fraction(1)
    for f, c in rule['ante'].items():
        s *= tri(p[f], c)
    return s

def predict(rules, p, default):
    best, lab = Fraction(0), default
    for r in rules:
        s = strength(r, p)
        if s > best:
            best, lab = s, r['cls']
    return lab

def acc(rules, data, default):
    ok = sum(1 for p, y in data if predict(rules, p, default) == y)
    return Fraction(ok, len(data))

def label(p):
    return 1 if p[0] >= 95 else 0

train = [((((7 * i) % 101), ((13 * i) % 101)), None) for i in range(200)]
train = [(p, label(p)) for p, _ in train]
test = [((((11 * i + 3) % 101), ((17 * i + 5) % 101)), None) for i in range(300)]
test = [(p, label(p)) for p, _ in test]

maj = max((0, 1), key=lambda c: sum(1 for _, y in train if y == c))

# Submission A: ONE rule, ZERO antecedent terms: 'IF true THEN majority'
A = [{'ante': {}, 'cls': maj}]
# Submission B: memorizer, one rule per distinct training point (peaked triangles)
seen = {}
for p, y in train:
    seen[p] = y
B = [{'ante': {0: p[0], 1: p[1]}, 'cls': y} for p, y in seen.items()]

rows = {}
for name, R in (('A_trivial_1rule', A), ('B_memorizer', B)):
    rows[name] = dict(
        train=acc(R, train, maj), test=acc(R, test, maj),
        n_rules=len(R), terms=sum(len(r['ante']) for r in R))
    r = rows[name]
    print(name, 'train_acc=%s (exact)' % r['train'], 'test_acc=%s' % r['test'],
          'rules=%d' % r['n_rules'], 'antecedent_terms=%d' % r['terms'])

# Both are verified with exact rational arithmetic -> both pass 'zero approximation'.
# Ranking flips by metric choice, which the spec never fixes:
A_, B_ = rows['A_trivial_1rule'], rows['B_memorizer']
assert B_['train'] == 1 and A_['train'] < 1
win_acc = 'B' if B_['train'] > A_['train'] else 'A'
win_rules = 'A' if A_['n_rules'] < B_['n_rules'] else 'B'
print('winner by train accuracy :', win_acc)
print('winner by fewest rules   :', win_rules)
assert win_acc != win_rules
print('test-acc gap (B-A) = %s -> memorizer gets 100%% train acc with no generalization claim checked'
      % float(B_['test'] - A_['test']))

# Dataset-choice exploit: verifier names no dataset, so submitter picks one.
degenerate = [(p, 0) for p, _ in train]
R = [{'ante': {}, 'cls': 0}]
acc_deg = acc(R, degenerate, 0)
print('Self-chosen single-class dataset: 1 rule, 0 terms, exact accuracy =', acc_deg)
assert acc_deg == 1
print('CONCLUSION: exact arithmetic certifies only reproducibility of a self-chosen metric,'
      ' not any scientific claim; no formal/exact target exists for this review-derived problem.')
