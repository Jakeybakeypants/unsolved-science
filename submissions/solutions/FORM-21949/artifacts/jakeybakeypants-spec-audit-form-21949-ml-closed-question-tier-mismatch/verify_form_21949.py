import random

# FORM-21949 audit: the problem is an empirical ML classification task (closed vs open
# questions on community QA sites), but verification demands tier1_formal /
# exact_numeric_verifier ('zero approximation'). No dataset, split, metric, threshold,
# or seed is specified. Pure-stdlib demo of the resulting gaming vectors.

def make(seed, n=2000):
    r = random.Random(seed)
    rows = []
    for _ in range(n):
        qid = r.getrandbits(48)          # stands in for a question-text hash
        length = r.randint(10, 400)
        code = r.random() < 0.3
        rep = r.random()
        p_closed = 0.08 + (0.05 if rep < 0.2 else 0.0)
        rows.append((qid, length, code, rep, r.random() < p_closed))
    return rows

def metrics(preds, rows):
    tp = sum(1 for p, x in zip(preds, rows) if p and x[4])
    fp = sum(1 for p, x in zip(preds, rows) if p and not x[4])
    fn = sum(1 for p, x in zip(preds, rows) if (not p) and x[4])
    acc = sum(1 for p, x in zip(preds, rows) if p == x[4]) / len(rows)
    f1 = 2 * tp / (2 * tp + fp + fn) if (2 * tp + fp + fn) else 0.0
    rec = tp / (tp + fn) if (tp + fn) else 0.0
    return acc, f1, rec

# 1) Metric gaming: constant 'open' predictor under class imbalance
fixed = make(0)
acc, f1, rec = metrics([False] * len(fixed), fixed)
print(f'[1] always-open baseline on seed0: acc={acc:.4f} recall_closed={rec:.2f} f1={f1:.2f}')
assert acc > 0.85 and rec == 0.0

# 2) Fixed-dataset memorizer gets an 'exact' perfect score on the fixed data
table = {x[0]: x[4] for x in fixed}
mem = lambda rows: [table.get(x[0], False) for x in rows]
acc0, f10, rec0 = metrics(mem(fixed), fixed)
print(f'[2] memorizer on fixed seed0: acc={acc0:.4f} f1={f10:.4f} recall={rec0:.4f}')
assert acc0 == 1.0 and f10 == 1.0

f1s, accs = [], []
for s in range(1, 21):
    d = make(s)
    a, f, _ = metrics(mem(d), d)
    accs.append(a)
    f1s.append(f)
print(f'    memorizer on 20 fresh seeds: mean acc={sum(accs)/20:.4f} mean f1={sum(f1s)/20:.4f}')
assert sum(f1s) / 20 < 0.05

# 3) 'Exact' value is not well-defined: same baseline gives different values per sample
base = []
for s in range(1, 21):
    d = make(s)
    base.append(metrics([False] * len(d), d)[0])
print(f'[3] always-open accuracy across 20 resamples: min={min(base):.4f} max={max(base):.4f} spread={max(base)-min(base):.4f}')
assert max(base) - min(base) > 0.01

print('CONCLUSION: a perfect, exactly-reproducible score (1.0) on the fixed set coexists with')
print('~0 generalization, and no zero-approximation numeric target exists for this empirical task.')
print('PROOF COMPLETE')
