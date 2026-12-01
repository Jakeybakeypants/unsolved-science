import random
import math
from fractions import Fraction

# Pure-stdlib demo (no numpy). Synthetic stand-in for an HSP90 residue-contact
# scoring task: each ligand has binary contacts with 5 key residues, and a
# noisy affinity that weakly depends on the contact count.

N = 180
K = 5


def make_set(seed):
    r = random.Random(seed)
    contacts = []
    aff = []
    for _ in range(N):
        c = [1 if r.random() < 0.5 else 0 for _ in range(K)]
        contacts.append(c)
        aff.append(0.3 * sum(c) + r.gauss(0.0, 1.0))
    return contacts, aff


def avg_ranks(x):
    n = len(x)
    order = sorted(range(n), key=lambda i: x[i])
    ranks = [Fraction(0)] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and x[order[j + 1]] == x[order[i]]:
            j += 1
        avg = Fraction(i + j + 2, 2)
        for t in range(i, j + 1):
            ranks[order[t]] = avg
        i = j + 1
    return ranks


def ordinal_ranks(x, tiebreak):
    n = len(x)
    order = sorted(range(n), key=lambda i: (x[i], tiebreak[i]))
    ranks = [Fraction(0)] * n
    for pos, idx in enumerate(order):
        ranks[idx] = Fraction(pos + 1)
    return ranks


def pearson_exact(a, b):
    n = len(a)
    ma = sum(a) / n
    mb = sum(b) / n
    cov = sum((u - ma) * (v - mb) for u, v in zip(a, b))
    va = sum((u - ma) ** 2 for u in a)
    vb = sum((v - mb) ** 2 for v in b)
    if cov == va == vb:
        return 1.0, True
    return float(cov) / math.sqrt(float(va) * float(vb)), False


contacts, aff = make_set(12345)
score = [sum(c) for c in contacts]  # genuine residue-contact scorer
rank_aff = avg_ranks(aff)

# 1) Same scorer, same data, same 'exact' Spearman: result depends on tie convention
rho_avg, _ = pearson_exact(avg_ranks(score), rank_aff)
r = random.Random(1)
rhos = []
for _ in range(200):
    tb = [r.random() for _ in range(N)]
    rho, _ = pearson_exact(ordinal_ranks(score, tb), rank_aff)
    rhos.append(rho)
# adversarial tie-break that leaks the label (e.g. 'sort by submission order')
rho_leak, _ = pearson_exact(ordinal_ranks(score, aff), rank_aff)
print('distinct score values (heavy ties):', len(set(score)), 'of', N)
print('Spearman, average-rank ties : %.4f' % rho_avg)
print('Spearman, random ordinal ties: min %.4f max %.4f' % (min(rhos), max(rhos)))
print('Spearman, label-leaking ties : %.4f' % rho_leak)

# 2) Memorizing lookup table: exact rho == 1 with zero residue-interaction content
table = {i: aff[i] for i in range(N)}
mem_score = [table[i] for i in range(N)]
rho_mem, exact_one = pearson_exact(avg_ranks(mem_score), rank_aff)
print('Memorizer on the fixed benchmark: rho = %.1f, exactly 1 as Fractions: %s' % (rho_mem, exact_one))

# 3) Same memorizer, same ligand ids, fresh molecules (different seed)
c2, aff2 = make_set(999)
mem2 = [table.get(i, 0.0) for i in range(N)]
rho_mem2, _ = pearson_exact(avg_ranks(mem2), avg_ranks(aff2))
rho_gen2, _ = pearson_exact(avg_ranks([sum(c) for c in c2]), avg_ranks(aff2))
print('Fresh set: memorizer rho = %.4f, contact scorer rho = %.4f' % (rho_mem2, rho_gen2))

THRESH = 0.9
print('Threshold', THRESH, '-> genuine scorer passes:', rho_avg >= THRESH,
      '| memorizer passes:', rho_mem >= THRESH)
assert rho_mem == 1.0 and exact_one
assert rho_avg < 0.6 and abs(rho_mem2) < 0.3
assert max(rhos) - min(rhos) > 0.01 and rho_leak > max(rhos)
print('PROOF: tier1_formal/exact_numeric_verifier cannot validate an empirical scoring function; exact checks are gamed by memorization and tie conventions.')
