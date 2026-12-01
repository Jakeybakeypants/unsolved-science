import math
import random

# FORM-21359 audit: D3R Grand Challenge 2 (blind pose / affinity ranking / relative free energy)
# is paired with tier1_formal + exact_numeric_verifier ('zero approximation').
# Stdlib only.

rng = random.Random(21359)
N = 30
true_dg = [rng.uniform(-12.0, -6.0) for _ in range(N)]
exp_dg = [t + rng.gauss(0.0, 0.4) for t in true_dg]  # assay noise ~0.4 kcal/mol


def exact_verifier(pred, ref):
    # what 'exact algebraic/numeric verification with zero approximation' means
    return sum(1 for p, r in zip(pred, ref) if p == r) / len(ref)


def rmse(a, b):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)) / len(a))


def ranks(x):
    order = sorted(range(len(x)), key=lambda i: x[i])
    r = [0.0] * len(x)
    for k, i in enumerate(order):
        r[i] = float(k)
    return r


def pearson(a, b):
    ma = sum(a) / len(a)
    mb = sum(b) / len(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    da = math.sqrt(sum((x - ma) ** 2 for x in a))
    db = math.sqrt(sum((y - mb) ** 2 for y in b))
    return num / (da * db)


def spearman(a, b):
    return pearson(ranks(a), ranks(b))


def kendall(a, b):
    c = d = 0
    n = len(a)
    for i in range(n):
        for j in range(i + 1, n):
            s = (a[i] - a[j]) * (b[i] - b[j])
            if s > 0:
                c += 1
            elif s < 0:
                d += 1
    return (c - d) / (n * (n - 1) / 2)


print('=== A. Exact verifier cannot represent a blind empirical prediction task ===')
oracle = list(true_dg)  # best conceivable physical model: knows the true latent DG
leak = list(exp_dg)     # copies the released experimental reference values
print('oracle exact-match fraction :', exact_verifier(oracle, exp_dg))
print('oracle RMSE vs assay (kcal/mol): %.3f (irreducible noise)' % rmse(oracle, exp_dg))
print('leaked-copy exact-match fraction:', exact_verifier(leak, exp_dg))
assert exact_verifier(oracle, exp_dg) == 0.0
assert exact_verifier(leak, exp_dg) == 1.0
print('=> zero-tolerance check rejects the perfect physical model and accepts a pure copy of')
print('   the public answer key; nothing enforces blindness (compute_runs_on=contributor_local).')

print()
print('=== B. Distinct observables are conflated / unspecified (no metric is named) ===')
shifted = [e + 3.0 for e in exp_dg]
mean_e = sum(exp_dg) / N
flat = [mean_e + rng.gauss(0.0, 0.01) for _ in range(N)]
print('rank-perfect, +3 kcal/mol offset: Spearman=%.3f Kendall=%.3f RMSE=%.3f' % (
    spearman(shifted, exp_dg), kendall(shifted, exp_dg), rmse(shifted, exp_dg)))
print('near-constant prediction       : Spearman=%.3f Kendall=%.3f RMSE=%.3f' % (
    spearman(flat, exp_dg), kendall(flat, exp_dg), rmse(flat, exp_dg)))
assert abs(spearman(shifted, exp_dg) - 1.0) < 1e-12
assert rmse(shifted, exp_dg) > 2.9
assert abs(spearman(flat, exp_dg)) < 0.5
print('=> ranking, absolute/relative free energy error, and pose RMSD can each be won while')
print('   failing the others; the spec never fixes which one (or threshold) defines success.')

print()
print('=== C. Pose RMSD is ill-defined without symmetry handling ===')
R = 1.4
ref = [(R * math.cos(math.radians(60 * i)), R * math.sin(math.radians(60 * i))) for i in range(6)]
pred = [ref[(i + 3) % 6] for i in range(6)]  # physically identical flipped benzene ring


def pose_rmsd(a, b):
    return math.sqrt(sum((x1 - x2) ** 2 + (y1 - y2) ** 2 for (x1, y1), (x2, y2) in zip(a, b)) / len(a))


naive = pose_rmsd(pred, ref)
best = min(
    pose_rmsd([pred[(s * i + k) % 6] for i in range(6)], ref)
    for k in range(6) for s in (1, -1)
)
print('naive atom-order RMSD  : %.3f A' % naive)
print('symmetry-corrected RMSD: %.3f A' % best)
assert naive > 2.7 and best < 1e-9
print('=> identical poses score 2.8 A or 0.0 A depending on unstated convention; an exact')
print('   verifier has no canonical answer.')

print()
print('RESULT: spec/verifier mismatch demonstrated (exact tier on a noisy, empirical, blind task).')
