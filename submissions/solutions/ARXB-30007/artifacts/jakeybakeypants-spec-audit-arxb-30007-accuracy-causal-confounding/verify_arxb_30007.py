import math
import random

# ARXB-30007 spec audit (stdlib only: math + random).
# The verification criterion is only 'fixed-seed benchmark container objectively beating the
# public baseline'. No metric, baseline, causal ground truth or lineage-aware split is defined.
# The statement itself says high predictive accuracy coexists with falsely identified 'causal'
# features. This script shows an accuracy-type criterion is satisfied by models with ZERO
# causal-feature recovery, and by a fixed-seed regeneration attack that uses no genome at all.

N, N_CLADES, N_POS_CLADES, N_HITCH, N_MARK, N_NOISE = 600, 30, 10, 40, 10, 100


def make(seed):
    r = random.Random(seed)
    clade = [r.randrange(N_CLADES) for _ in range(N)]
    y = [1 if c < N_POS_CLADES else 0 for c in clade]  # phenotype = one causal variant acquired once on an ancestral branch
    cols, kind = [], []
    cols.append(list(y)); kind.append('causal')
    for _ in range(N_HITCH):  # hitchhiking SNPs on the same branch (perfect linkage)
        cols.append(list(y)); kind.append('hitch')
    for k in range(N_CLADES):  # clade-defining markers
        for _ in range(N_MARK):
            cols.append([1 if c == k else 0 for c in clade]); kind.append('clade')
    for _ in range(N_NOISE):
        cols.append([1 if r.random() < 0.05 else 0 for _ in range(N)]); kind.append('noise')
    order = list(range(len(cols)))
    r.shuffle(order)
    cols = [cols[i] for i in order]
    kind = [kind[i] for i in order]
    return cols, kind, y, clade


def pearson(a, b):
    n = len(a)
    ma, mb = sum(a) / n, sum(b) / n
    sab = sum((x - ma) * (z - mb) for x, z in zip(a, b))
    saa = sum((x - ma) ** 2 for x in a)
    sbb = sum((z - mb) ** 2 for z in b)
    if saa == 0 or sbb == 0:
        return 0.0
    return sab / math.sqrt(saa * sbb)


cols, kind, y, clade = make(7)
P = len(cols)
cidx = kind.index('causal')
print(f'strains={N}, SNP features={P}, positive rate={sum(y)/N:.3f}')

# Public 'baseline': majority class
rate = sum(y) / N
base = max(rate, 1 - rate)
print(f'majority-class baseline accuracy = {base:.3f}')

# (1) Columns identical to the phenotype: causal + hitchhikers
ident = [j for j in range(P) if cols[j] == y]
acc_each = [sum(1 for i in range(N) if cols[j][i] == y[i]) / N for j in ident]
print(f'features identical to phenotype: {len(ident)} (1 causal + {len(ident)-1} hitchhikers)')
print(f'single-feature accuracy of each: min={min(acc_each):.3f} max={max(acc_each):.3f}')

# (1b) Model using ONLY a hitchhiker (causal column NOT used) still gets perfect accuracy
hitch_j = next(j for j in range(P) if kind[j] == 'hitch')
acc_hitch = sum(1 for i in range(N) if cols[hitch_j][i] == y[i]) / N
print(f'hitchhiker-only model (causal variant unused) accuracy = {acc_hitch:.3f}')

# (2) Lineage-only model: causal and hitchhiker columns deleted; uses only clade markers
clade_cols = [j for j in range(P) if kind[j] == 'clade']
assert not (set(clade_cols) & set(ident))
r = random.Random(1)
idx = list(range(N)); r.shuffle(idx)
tr, te = idx[:420], idx[420:]
sig = lambda i: tuple(cols[j][i] for j in clade_cols)
votes = {}
for i in tr:
    v = votes.setdefault(sig(i), [0, 0])
    v[y[i]] += 1
pred = {s: int(v[1] > v[0]) for s, v in votes.items()}
acc_lineage = sum(1 for i in te if pred.get(sig(i), 0) == y[i]) / len(te)
print(f'lineage-only model (0 causal features) held-out accuracy = {acc_lineage:.3f}')

# (3) Feature attribution by association: ties at the top
corr = [abs(pearson(cols[j], y)) for j in range(P)]
mx = max(corr)
cands = [j for j in range(P) if corr[j] >= mx - 1e-9]
print(f'features tied for top association |r|={mx:.3f}: {len(cands)}; causal included: {cidx in cands}')
rr = random.Random(3)
trials = 5000
hits = sum(1 for _ in range(trials) if rr.choice(cands) == cidx) / trials
print(f'P(top-ranked feature is truly causal) ~ {hits:.4f} (exact 1/{len(cands)} = {1/len(cands):.4f})')
print(f'=> accuracy {acc_each[0]:.3f} vs baseline {base:.3f}: BEATS baseline, yet causal precision ~{100/len(cands):.1f}%')

# (4) Fixed-seed benchmark: attacker regenerates labels from the public seed, uses no genome
_, _, y2, _ = make(7)
acc_seed = sum(1 for a, b in zip(y2, y) if a == b) / N
print(f'seed-regeneration attack (no genomic features used) accuracy = {acc_seed:.3f}')

assert acc_each[0] == 1.0 and acc_hitch == 1.0 and acc_lineage > 0.95
assert len(cands) == len(ident) and hits < 0.06 and acc_seed == 1.0
print('LOOPHOLE CONFIRMED: accuracy-vs-baseline criterion cannot distinguish causal discovery from confounded or memorized models.')
