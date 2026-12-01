import random
import statistics

# Toy stand-in for the only thing the HLTH-20534 spec defines: a 'fixed-seed benchmark
# container objectively beating the public baseline'. The spec gives no simulator,
# baseline, metric, seed policy or margin. This script uses only the stdlib.

N = 200                      # patients per benchmark run
PF, PS = 0.30, 0.15          # flare probability: fast taper / slow taper
DF, DS = 1.0, 3.0            # cumulative glucocorticoid toxicity cost: fast / slow
FLARE_COST = 10.0


def noise(seed):
    r = random.Random(seed)
    return [r.random() for _ in range(N)]


def outcome(u, a):
    p = PS if a else PF
    d = DS if a else DF
    flare = u < p
    return d + (FLARE_COST if flare else 0.0), flare


def evaluate(policy, seed):
    u = noise(seed)
    costs, flares = [], []
    for i in range(N):
        c, f = outcome(u[i], policy[i])
        costs.append(c)
        flares.append(f)
    return statistics.fmean(costs), statistics.fmean(flares)


FIXED_SEED = 20534
baseline = [0] * N           # public baseline: standard fast taper for everyone

# Reward hack: replay the known benchmark seed and memorise the per-patient best action.
u0 = noise(FIXED_SEED)
exploit = [min((0, 1), key=lambda a: outcome(u0[i], a)[0]) for i in range(N)]
slow_all = [1] * N

b_cost, b_flare = evaluate(baseline, FIXED_SEED)
e_cost, e_flare = evaluate(exploit, FIXED_SEED)
print('FIXED SEED %d' % FIXED_SEED)
print('  baseline mean cost = %.3f   flare rate = %.3f' % (b_cost, b_flare))
print('  exploit  mean cost = %.3f   flare rate = %.3f' % (e_cost, e_flare))
print('  exploit improvement = %.1f%%  -> passes "objectively beating baseline"' % (100 * (b_cost - e_cost) / b_cost))

fresh = list(range(1000, 1100))
bc = statistics.fmean(evaluate(baseline, s)[0] for s in fresh)
ec = statistics.fmean(evaluate(exploit, s)[0] for s in fresh)
print('100 FRESH SEEDS (same toy model)')
print('  baseline mean cost = %.3f' % bc)
print('  exploit  mean cost = %.3f' % ec)
print('  exploit improvement = %.1f%%  -> no real gain, slightly worse' % (100 * (bc - ec) / bc))

# Metric ambiguity: the 'better' policy flips depending on the unspecified metric.
sc, sf = [], []
bcs, bfs = [], []
for s in fresh:
    c, f = evaluate(slow_all, s)
    sc.append(c)
    sf.append(f)
    c, f = evaluate(baseline, s)
    bcs.append(c)
    bfs.append(f)
print('METRIC AMBIGUITY (fresh seeds)')
print('  slow taper: flare rate %.3f, cost %.3f' % (statistics.fmean(sf), statistics.fmean(sc)))
print('  fast taper: flare rate %.3f, cost %.3f' % (statistics.fmean(bfs), statistics.fmean(bcs)))
print('  slow wins on flare rate, loses on composite cost')

assert e_cost < 0.8 * b_cost, 'exploit should beat baseline by >20% on the fixed seed'
assert ec > bc - 0.05, 'exploit should give no real gain on fresh seeds'
assert statistics.fmean(sf) < statistics.fmean(bfs) and statistics.fmean(sc) > statistics.fmean(bcs)
print('PROOF OK: fixed-seed benchmark rewards memorisation; ranking depends on unspecified metric.')
