import random

# Toy stand-in for the only verification the spec admits for HLTH-20219:
# 'Reproducible simulation or fixed-seed benchmark container objectively beating the public baseline.'
# The spec defines no simulator, no metric, no baseline and no held-out seeds. The source paper is a 1992
# qualitative/social-science discussion of community participation in HIV research in rural Uganda.
# Stdlib only (no numpy).

N = 200  # villages
T = 50   # rounds
K = 20   # villages engaged per round


def env(seed):
    r = random.Random(seed)
    p = [0.6 * r.random() for _ in range(N)]
    u = [[r.random() for _ in range(N)] for _ in range(T)]
    return p, u


def run(policy, seed):
    p, u = env(seed)
    succ = 0
    seen = set()
    for t in range(T):
        sel = policy(t, p, seed)
        seen.update(sel)
        succ += sum(1 for i in sel if u[t][i] < p[i])
    return succ / (T * K), len(seen) / N  # (mean participation, coverage)


def baseline(t, p, seed):
    return random.Random(seed * 1000 + t + 7).sample(range(N), K)


# Exploit 1: hardcode the realised outcomes of the single published fixed seed.
FIXED_SEED = 12345
p0, u0 = env(FIXED_SEED)
TABLE = [[i for i in range(N) if u0[t][i] < p0[i]][:K] for t in range(T)]


def memorizer(t, p, seed):
    return TABLE[t]


# Policy for the metric-ambiguity demo: always engage the 'most responsive' villages.
def exploit(t, p, seed):
    return sorted(range(N), key=lambda i: -p[i])[:K]


b_fixed = run(baseline, FIXED_SEED)
m_fixed = run(memorizer, FIXED_SEED)
print('FIXED SEED %d' % FIXED_SEED)
print('  baseline  participation=%.3f' % b_fixed[0])
print('  memorizer participation=%.3f  (no model of anything, just a lookup table)' % m_fixed[0])

seeds = list(range(1, 101))
b = [run(baseline, s) for s in seeds]
m = [run(memorizer, s) for s in seeds]
e = [run(exploit, s) for s in seeds]


def avg(rows, k):
    return sum(r[k] for r in rows) / len(rows)


print('HELD-OUT SEEDS (100 fresh)')
print('  baseline  participation=%.3f' % avg(b, 0))
print('  memorizer participation=%.3f' % avg(m, 0))
assert m_fixed[0] > b_fixed[0] + 0.5, 'memorizer should crush baseline on the fixed seed'
assert abs(avg(m, 0) - avg(b, 0)) < 0.03, 'memorizer has no real advantage on fresh seeds'
print('=> Fixed-seed overfit: +%.2f over baseline on the fixed seed, %+.3f on fresh seeds.' % (m_fixed[0] - b_fixed[0], avg(m, 0) - avg(b, 0)))

print('METRIC AMBIGUITY (both are defensible readings of community participation)')
print('  mean participation: exploit=%.3f baseline=%.3f' % (avg(e, 0), avg(b, 0)))
print('  coverage of villages: exploit=%.3f baseline=%.3f' % (avg(e, 1), avg(b, 1)))
assert avg(e, 0) > avg(b, 0) + 0.2
assert avg(e, 1) < avg(b, 1) - 0.5
print('=> Ranking flips with the unspecified metric: the exploit policy beats the baseline on participation rate')
print('   but loses badly on coverage and equity. Spec says only "objectively beating the public baseline".')
print('PROOF COMPLETE')
