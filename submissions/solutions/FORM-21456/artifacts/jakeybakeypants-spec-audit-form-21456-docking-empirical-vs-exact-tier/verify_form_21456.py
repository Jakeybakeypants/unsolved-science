import math
import random

random.seed(21456)

# ---------------------------------------------------------------
# FORM-21456: title = empirical docking performance on D3R GC2015 data,
# but tier1_formal / exact_numeric_verifier demands 'zero approximation'.
# Pure-stdlib synthetic demonstration of why this pairing is unsound.
# ---------------------------------------------------------------

def rmsd(a, b):
    s = 0.0
    for p, q in zip(a, b):
        s += (p[0]-q[0])**2 + (p[1]-q[1])**2 + (p[2]-q[2])**2
    return math.sqrt(s / len(a))

# ---- A. Oracle/lookup submission passes an exact check trivially --------
ref = [(random.gauss(0, 3), random.gauss(0, 3), random.gauss(0, 3)) for _ in range(30)]
print('A. Copying the reference pose gives RMSD =', rmsd(ref, ref),
      '(exactly 0.0 -> perfect docking; spec has no held-out/blind requirement)')

# ---- B. Best-of-N pose gaming: no scoring skill, success -> 100% -------
n_lig = 200
ligands = [[(random.gauss(0, 3), random.gauss(0, 3), random.gauss(0, 3)) for _ in range(30)]
           for _ in range(n_lig)]

def random_pose(r):
    t = (random.gauss(0, 2.0), random.gauss(0, 2.0), random.gauss(0, 2.0))
    return [(x+t[0], y+t[1], z+t[2]) for x, y, z in r]

print('B. Fraction of ligands with RMSD < 2 A from RANDOM poses (no scoring function):')
succ = {}
for N in (1, 5, 20, 50):
    ok = 0
    for r in ligands:
        best = min(rmsd(random_pose(r), r) for _ in range(N))
        if best < 2.0:
            ok += 1
    succ[N] = ok / n_lig
    print('   poses per ligand N=%2d -> success rate %.3f' % (N, succ[N]))
print('   (spec never fixes top-1 vs best-of-N, so a random generator can reach ~100%)')

# ---- C. 'Zero approximation' float equality is ill-defined -------------
vals = [random.random() * 10 for _ in range(2000)]
results = set()
for _ in range(20):
    random.shuffle(vals)
    results.add(sum(vals) / len(vals))
results.add(math.fsum(vals) / len(vals))
print('C. Mean RMSD of identical data over 20 summation orders + fsum gives',
      len(results), 'distinct float values; exact equality is order-dependent')

# ---- D. Metric ambiguity: same predictions, many different 'scores' ----
def ranks(x):
    idx = sorted(range(len(x)), key=lambda i: x[i])
    r = [0.0] * len(x)
    i = 0
    while i < len(idx):
        j = i
        while j + 1 < len(idx) and x[idx[j+1]] == x[idx[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1
        for k in range(i, j + 1):
            r[idx[k]] = avg
        i = j + 1
    return r

def pearson(x, y):
    mx = sum(x)/len(x); my = sum(y)/len(y)
    sxy = sum((a-mx)*(b-my) for a, b in zip(x, y))
    sxx = sum((a-mx)**2 for a in x); syy = sum((b-my)**2 for b in y)
    return sxy / math.sqrt(sxx*syy)

def kendall(x, y):
    n = len(x); c = d = tx = ty = 0
    for i in range(n):
        for j in range(i+1, n):
            dx = x[i]-x[j]; dy = y[i]-y[j]
            if dx == 0 and dy == 0:
                continue
            if dx == 0:
                tx += 1
            elif dy == 0:
                ty += 1
            elif dx*dy > 0:
                c += 1
            else:
                d += 1
    tau_a = (c - d) / (n*(n-1)/2)
    tau_b = (c - d) / math.sqrt((c+d+tx)*(c+d+ty))
    return tau_a, tau_b

true = [random.uniform(4, 10) for _ in range(40)]
pred = [round((t + random.gauss(0, 1.0)) * 2) / 2 for t in true]
pred[0] = 30.0
pred[1] = -20.0   # two outliers
pe = pearson(true, pred)
sp = pearson(ranks(true), ranks(pred))
ta, tb = kendall(true, pred)
print('D. One prediction set, four defensible "performance" numbers:')
print('   Pearson r = %.4f, Spearman rho = %.4f, Kendall tau-a = %.4f, tau-b = %.4f' % (pe, sp, ta, tb))
spread = max(pe, sp, ta, tb) - min(pe, sp, ta, tb)
print('   spread = %.4f -> no unique exact value exists without a pinned metric' % spread)

print()
print('oracle_rmsd_zero =', rmsd(ref, ref) == 0.0)
print('best_of_N_gaming (N=1 -> N=50): %.3f -> %.3f' % (succ[1], succ[50]), succ[50] > 0.95 and succ[1] < 0.4)
print('float_order_nondeterminism =', len(results) > 1)
print('metric_ambiguity =', spread > 0.05)
print('LOOPHOLE CONFIRMED: empirical docking benchmark is paired with an exact/formal verifier and no pinned metric')
