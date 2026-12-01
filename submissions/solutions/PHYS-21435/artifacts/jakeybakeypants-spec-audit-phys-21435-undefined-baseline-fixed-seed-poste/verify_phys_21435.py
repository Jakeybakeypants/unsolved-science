import math
import random

# Stdlib-only demonstration (no numpy/scipy needed).
# PHYS-21435 is a conference-session poster listing ("I Posters") on EarthScope crustal
# structure. It is routed to tier2_simulation / docker_benchmark with criteria
# "fixed-seed benchmark container objectively beating the public baseline".
# The spec defines no dataset, metric, baseline, seed policy or held-out set.
# We build a toy Moho-depth benchmark of exactly that shape and show two exploits:
#  (1) a fixed-seed answer-table 'solution' scores RMSE 0 and 'beats' every baseline,
#      but is far worse than the baseline on held-out seeds;
#  (2) 'beats the public baseline' is not identifiable: the verdict flips with the
#      baseline choice, since the spec names none.

N = 16
NST = 40
FIXED_SEED = 2015


def world(seed):
    r = random.Random(seed)
    a1 = r.uniform(3, 7)
    a2 = r.uniform(2, 5)
    p1 = r.uniform(0, 6.28)
    p2 = r.uniform(0, 6.28)
    k1 = r.uniform(0.15, 0.4)
    k2 = r.uniform(0.15, 0.4)
    truth = []
    for i in range(N):
        for j in range(N):
            truth.append(35.0 + a1 * math.sin(k1 * i + p1) + a2 * math.cos(k2 * j + p2) + r.gauss(0, 1.5))
    cells = r.sample(range(N * N), NST)
    stations = []
    for c in cells:
        stations.append((c // N, c % N, truth[c] + r.gauss(0, 0.5)))
    return truth, stations


def mean_baseline(stations):
    m = sum(s[2] for s in stations) / len(stations)
    return [m] * (N * N)


def idw(stations):
    out = []
    for i in range(N):
        for j in range(N):
            num = 0.0
            den = 0.0
            hit = None
            for (si, sj, v) in stations:
                d2 = (si - i) ** 2 + (sj - j) ** 2
                if d2 == 0:
                    hit = v
                    break
                w = 1.0 / d2
                num += w * v
                den += w
            out.append(hit if hit is not None else num / den)
    return out


MEMO_TABLE = world(FIXED_SEED)[0]  # 'hard-coded' answer table for the public fixed seed


def memorizer(stations):
    return list(MEMO_TABLE)  # ignores the observations entirely


def rmse(pred, truth):
    return math.sqrt(sum((p - t) ** 2 for p, t in zip(pred, truth)) / len(truth))


print("=== Part 1: fixed-seed benchmark (seed=%d) ===" % FIXED_SEED)
truth, st = world(FIXED_SEED)
r_mean = rmse(mean_baseline(st), truth)
r_idw = rmse(idw(st), truth)
r_memo = rmse(memorizer(st), truth)
print("baseline mean-of-stations RMSE (km): %.4f" % r_mean)
print("baseline IDW RMSE (km):              %.4f" % r_idw)
print("seed-memorizer RMSE (km):            %.6f" % r_memo)
assert r_memo < 1e-9 and r_memo < r_idw < r_mean
print("-> memorizer 'objectively beats the public baseline' with zero error, no geophysics.")

print()
print("=== Part 2: 40 held-out seeds ===")
seeds = list(range(1000, 1040))
sm = si = sz = 0.0
worlds = []
for s in seeds:
    t, stn = world(s)
    p_idw = idw(stn)
    p_mean = mean_baseline(stn)
    worlds.append((t, p_mean, p_idw))
    sm += rmse(p_mean, t)
    si += rmse(p_idw, t)
    sz += rmse(memorizer(stn), t)
sm /= len(seeds)
si /= len(seeds)
sz /= len(seeds)
print("mean baseline held-out RMSE: %.3f" % sm)
print("IDW baseline held-out RMSE:  %.3f" % si)
print("memorizer held-out RMSE:     %.3f" % sz)
assert sz > sm > si
print("-> the 'winner' on the fixed seed is worse than even the trivial mean baseline held-out (%.2fx)." % (sz / sm))

print()
print("=== Part 3: 'beats the public baseline' is not identifiable ===")
# candidate = mean + lam*(IDW-mean); scan lam for one that passes vs the weak baseline and fails vs the strong one
found = None
for k in range(1, 20):
    lam = k * 0.05
    tot = 0.0
    for (t, pm, pi) in worlds:
        pred = [a + lam * (b - a) for a, b in zip(pm, pi)]
        tot += rmse(pred, t)
    tot /= len(worlds)
    if si < tot < sm:
        found = (lam, tot)
        break
assert found is not None
print("candidate lam=%.2f RMSE=%.3f" % found)
print("  vs mean baseline (%.3f): %s" % (sm, "PASS" if found[1] < sm else "FAIL"))
print("  vs IDW baseline  (%.3f): %s" % (si, "PASS" if found[1] < si else "FAIL"))
print("Same submission, same data: verdict depends entirely on which unspecified baseline is used.")

print()
print("RESULT: spec admits seed-memorization and baseline-ambiguity exploits; no dataset/metric/baseline/held-out defined.")
