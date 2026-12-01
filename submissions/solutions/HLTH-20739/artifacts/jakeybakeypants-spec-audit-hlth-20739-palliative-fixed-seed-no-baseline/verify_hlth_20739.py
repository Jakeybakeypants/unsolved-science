import random

N = 500
FIXED_SEED = 0


def cohort(seed, n=N):
    r = random.Random(seed)
    pts = []
    for _ in range(n):
        prog = r.uniform(0, 36)
        comorb = r.randint(0, 5)
        noise = r.random() < 0.2
        pts.append((prog, comorb, noise))
    return pts


def def_a(p):
    return p[0] <= 12


def def_b(p):
    return p[1] >= 3 or p[0] <= 6


def labels(pts, d):
    out = []
    for p in pts:
        y = d(p)
        if p[2]:
            y = not y
        out.append(int(y))
    return out


def acc(pred, y):
    return sum(1 for a, b in zip(pred, y) if a == b) / len(y)


def majority(y):
    return [1 if sum(y) * 2 > len(y) else 0] * len(y)


# Fixed-seed benchmark: the spec names no simulator, metric, or public baseline.
fixed = cohort(FIXED_SEED)
yf = labels(fixed, def_a)
baseline_fixed = acc(majority(yf), yf)

# Exploit: hard-code the fixed-seed labels, with no clinical model at all.
LUT = list(yf)
exploit_fixed = acc(LUT, yf)

# Same exploit on fresh seeds, and an honest threshold model for comparison.
fresh_exploit = []
fresh_base = []
fresh_honest = []
for s in range(1, 41):
    pts = cohort(s)
    y = labels(pts, def_a)
    fresh_exploit.append(acc(LUT, y))
    fresh_base.append(acc(majority(y), y))
    fresh_honest.append(acc([int(def_a(p)) for p in pts], y))

me = sum(fresh_exploit) / len(fresh_exploit)
mb = sum(fresh_base) / len(fresh_base)
mh = sum(fresh_honest) / len(fresh_honest)

print('fixed-seed baseline acc      : %.3f' % baseline_fixed)
print('fixed-seed lookup exploit acc: %.3f' % exploit_fixed)
print('fresh-seed baseline acc      : %.3f' % mb)
print('fresh-seed lookup exploit acc: %.3f' % me)
print('fresh-seed honest model acc   : %.3f' % mh)

# Definition ambiguity: two reasonable definitions of palliative status disagree.
ya = [int(def_a(p)) for p in fixed]
yb = [int(def_b(p)) for p in fixed]
dis = sum(1 for a, b in zip(ya, yb) if a != b) / N
print('definition A vs B disagreement on identical cohort: %.3f' % dis)
print('prevalence A: %.3f  prevalence B: %.3f' % (sum(ya) / N, sum(yb) / N))
the_honest_vs_b = acc(ya, labels(fixed, def_b))
print('model of def A scored against def B labels: %.3f' % the_honest_vs_b)

assert exploit_fixed == 1.0 and exploit_fixed > baseline_fixed
assert me < mb
assert dis > 0.2
print('PROOF: fixed-seed lookup gets perfect score and beats baseline, but is worse than baseline on fresh seeds; outcome label depends on an unspecified definition.')
