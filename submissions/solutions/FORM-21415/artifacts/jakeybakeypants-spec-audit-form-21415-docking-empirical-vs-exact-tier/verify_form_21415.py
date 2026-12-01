import math
import random

# FORM-21415: 'Protein-ligand pose and affinity prediction: Lessons from D3R Grand Challenge 3'
# Catalog verification: tier1_formal / exact_numeric_verifier / 'zero approximation'.
# The underlying task is empirical (pose RMSD vs crystal structures, affinity ranking vs
# measured data). This script uses only the stdlib and shows four concrete consequences
# of attaching an exact, zero-tolerance verifier to those observables.

def rmsd(a, b):
    s = 0.0
    for p, q in zip(a, b):
        s += sum((x - y) ** 2 for x, y in zip(p, q))
    return math.sqrt(s / len(a))

# ---------------------------------------------------------------
# 1. Pose RMSD is undefined until atom mapping / symmetry handling is fixed.
#    A para-substituted benzene ring flipped 180 degrees about its long axis is the
#    chemically identical pose, but a naive in-place RMSD calls it a large error.
# ---------------------------------------------------------------
def ring():
    atoms = []
    for k in range(6):
        t = math.radians(60 * k)
        atoms.append((1.40 * math.cos(t), 1.40 * math.sin(t), 0.0))
    for k in (1, 2, 4, 5):  # ortho/meta hydrogens, para positions 0 and 3 carry substituents
        t = math.radians(60 * k)
        atoms.append((2.48 * math.cos(t), 2.48 * math.sin(t), 0.0))
    atoms.append((2.9, 0.0, 0.0))    # substituent on atom 0
    atoms.append((-2.9, 0.0, 0.0))   # substituent on atom 3
    return atoms

ref = ring()
flipped = [(x, -y, -z) for (x, y, z) in ref]  # 180 deg rotation about the x axis
naive = rmsd(ref, flipped)

# symmetry-corrected: best over relabelings of the equivalent atoms (ring flip permutation)
perm = {0: 0, 1: 5, 2: 4, 3: 3, 4: 2, 5: 1}
# hydrogens listed in order 1,2,4,5 -> indices 6..9 ; flip maps 1<->5, 2<->4
hperm = {6: 9, 7: 8, 8: 7, 9: 6}
perm.update(hperm)
perm[10] = 10
perm[11] = 11
relabeled = [flipped[perm[i]] for i in range(len(ref))]
sym = rmsd(ref, relabeled)
print('[1] same physical pose: naive RMSD = %.3f A, symmetry-corrected RMSD = %.3e A' % (naive, sym))
assert naive > 1.0 and sym < 1e-9

# ---------------------------------------------------------------
# 2. 'Zero approximation' on floating-point geometry: an exactly equivalent pose
#    (rotate by theta, then by -theta) is not bit-identical, so exact equality fails,
#    and the spec gives no tolerance.
# ---------------------------------------------------------------
random.seed(7)
coords = [(random.uniform(-10, 10), random.uniform(-10, 10), random.uniform(-10, 10)) for _ in range(30)]

def rotz(c, th):
    ct, st = math.cos(th), math.sin(th)
    return [(ct * x - st * y, st * x + ct * y, z) for x, y, z in c]

nonexact = 0
maxerr = 0.0
trials = 200
for i in range(trials):
    th = 0.01 + 0.03 * i
    back = rotz(rotz(coords, th), -th)
    if back != coords:
        nonexact += 1
    maxerr = max(maxerr, max(abs(a - b) for p, q in zip(back, coords) for a, b in zip(p, q)))
print('[2] identical poses failing exact ==: %d/%d, max coordinate error %.2e A' % (nonexact, trials, maxerr))
assert nonexact > 0

# ---------------------------------------------------------------
# 3. Affinity ranking metric is ambiguous: tau-a, tau-b, and Spearman differ with ties,
#    and a constant predictor is undefined (division by zero) under tau-b.
# ---------------------------------------------------------------
def kendall(x, y):
    n = len(x)
    c = d = tx = ty = 0
    for i in range(n):
        for j in range(i + 1, n):
            dx = (x[i] > x[j]) - (x[i] < x[j])
            dy = (y[i] > y[j]) - (y[i] < y[j])
            if dx * dy > 0:
                c += 1
            elif dx * dy < 0:
                d += 1
            else:
                if dx != 0:
                    tx += 1
                if dy != 0:
                    ty += 1
    n0 = n * (n - 1) / 2
    tau_a = (c - d) / n0
    den = math.sqrt((n0 - tx) * (n0 - ty))
    tau_b = (c - d) / den if den > 0 else float('nan')
    return tau_a, tau_b

def ranks(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r

def pearson(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    da = math.sqrt(sum((x - ma) ** 2 for x in a))
    db = math.sqrt(sum((y - mb) ** 2 for y in b))
    return num / (da * db) if da * db > 0 else float('nan')

truth = [1, 2, 3, 4, 5, 6]
coarse = [1, 1, 1, 2, 2, 2]
ta, tb = kendall(truth, coarse)
sp = pearson(ranks(truth), ranks(coarse))
print('[3] coarse 2-bin predictor: tau-a=%.4f tau-b=%.4f spearman=%.4f' % (ta, tb, sp))
const = [3] * 6
ca, cb = kendall(truth, const)
print('    constant predictor: tau-a=%.4f tau-b=%s' % (ca, cb))
assert abs(tb - ta) > 0.05 and math.isnan(cb)

# ---------------------------------------------------------------
# 4. Exact verification against public reference data rewards memorisation: a lookup
#    table of the published affinities gets a perfect exact score with no model.
# ---------------------------------------------------------------
random.seed(1)
public_affinity = {'lig%02d' % i: round(random.uniform(4, 10), 3) for i in range(40)}
def memorizer(name):
    return public_affinity[name]
names = sorted(public_affinity)
pred = [memorizer(n) for n in names]
ref_v = [public_affinity[n] for n in names]
rho = pearson(ranks(pred), ranks(ref_v))
exact = all(a == b for a, b in zip(pred, ref_v))
print('[4] memorising lookup: spearman=%.3f, exact match on all %d ligands = %s' % (rho, len(names), exact))
assert exact and abs(rho - 1.0) < 1e-12

print('CONCLUSION: the exact/zero-approximation formal tier cannot define or robustly score an empirical pose/affinity benchmark.')
