import math
import random

# SOC-20669 spec audit repro. Pure stdlib (no numpy/scipy needed).
# Claim: the problem ('Rational and ambitious legislators? Role theory ...') has no
# concrete estimand, and the competing constructs (role orientation vs. ambition)
# are not identified from the observables a 'protocol_peer_review' / 'in-silico
# screening' stage would use. Any 'screening' verdict then depends on seed/tie-break.

# ---------- Part 1: exact non-identifiability ----------
# Loyalty votes depend on role (r) and ambition (a) only through r + a.
def sigmoid(z):
    return 1.0 / (1.0 + math.exp(-z))

def loglik(r, a, k, n):
    p = sigmoid(r + a)
    return k * math.log(p) + (n - k) * math.log(1 - p)

n, k = 1000, 730
pairs = [(1.0, 0.0), (0.5, 0.5), (-3.0, 4.0), (6.0, -5.0), (0.0, 1.0)]
lls = [loglik(r, a, k, n) for r, a in pairs]
print('Part 1: log-likelihood for (role, ambition) pairs with r+a = 1')
for (r, a), ll in zip(pairs, lls):
    print('  role=%5.1f ambition=%5.1f  loglik=%.12f' % (r, a, ll))
spread = max(lls) - min(lls)
print('  max loglik spread = %.3e' % spread)
assert spread < 1e-9, 'expected exact flat likelihood ridge'
print('  => pure-role (a=0), pure-ambition (r=0) and mixed theories fit IDENTICALLY.')

# ---------- Part 2: near-collinear proxies, seed-dependent verdict ----------
def ols2(x1, x2, y):
    m = len(y)
    m1 = sum(x1) / m
    m2 = sum(x2) / m
    my = sum(y) / m
    s11 = s22 = s12 = s1y = s2y = 0.0
    for u, v, w in zip(x1, x2, y):
        du, dv, dw = u - m1, v - m2, w - my
        s11 += du * du
        s22 += dv * dv
        s12 += du * dv
        s1y += du * dw
        s2y += dv * dw
    det = s11 * s22 - s12 * s12
    b1 = (s22 * s1y - s12 * s2y) / det
    b2 = (s11 * s2y - s12 * s1y) / det
    rss = 0.0
    for u, v, w in zip(x1, x2, y):
        e = (w - my) - b1 * (u - m1) - b2 * (v - m2)
        rss += e * e
    sig2 = rss / (m - 3)
    se1 = math.sqrt(sig2 * s22 / det)
    se2 = math.sqrt(sig2 * s11 / det)
    return b1, b2, se1, se2

rho = 0.98          # role-proxy and ambition-proxy are almost the same observable
N = 300
true_b = 0.3        # TRUE model: role and ambition matter exactly equally
seeds = 400
role_wins = 0
role_only_sig = 0
amb_only_sig = 0
se_list = []
for s in range(seeds):
    rng = random.Random(s)
    x1 = [rng.gauss(0, 1) for _ in range(N)]
    x2 = [rho * u + math.sqrt(1 - rho * rho) * rng.gauss(0, 1) for u in x1]
    y = [true_b * u + true_b * v + rng.gauss(0, 1) for u, v in zip(x1, x2)]
    b1, b2, se1, se2 = ols2(x1, x2, y)
    se_list.append(se1)
    if b1 > b2:
        role_wins += 1
    t1, t2 = b1 / se1, b2 / se2
    if abs(t1) > 1.96 and abs(t2) <= 1.96:
        role_only_sig += 1
    if abs(t2) > 1.96 and abs(t1) <= 1.96:
        amb_only_sig += 1

frac = role_wins / seeds
print('\nPart 2: true role effect == ambition effect == %.2f, proxy corr = %.2f, N=%d' % (true_b, rho, N))
print('  mean SE of each coefficient = %.3f (effect size %.2f)' % (sum(se_list) / len(se_list), true_b))
print('  seeds where "role theory beats ambition" (b_role > b_amb): %.1f%%' % (100 * frac))
print('  seeds where ONLY role is significant: %d / %d' % (role_only_sig, seeds))
print('  seeds where ONLY ambition is significant: %d / %d' % (amb_only_sig, seeds))
assert 0.3 < frac < 0.7
assert role_only_sig > 10 and amb_only_sig > 10

# ---------- Part 3: fixed-seed cherry-picking ----------
fav_role = [s for s in range(seeds) if False]
best_role_seed = None
best_amb_seed = None
best_role_gap = -1e9
best_amb_gap = -1e9
for s in range(seeds):
    rng = random.Random(s)
    x1 = [rng.gauss(0, 1) for _ in range(N)]
    x2 = [rho * u + math.sqrt(1 - rho * rho) * rng.gauss(0, 1) for u in x1]
    y = [true_b * u + true_b * v + rng.gauss(0, 1) for u, v in zip(x1, x2)]
    b1, b2, _, _ = ols2(x1, x2, y)
    if b1 - b2 > best_role_gap:
        best_role_gap, best_role_seed = b1 - b2, s
    if b2 - b1 > best_amb_gap:
        best_amb_gap, best_amb_seed = b2 - b1, s
print('\nPart 3: a contributor controlling the seed can "confirm" either theory')
print('  seed %d: role exceeds ambition by %.3f' % (best_role_seed, best_role_gap))
print('  seed %d: ambition exceeds role by %.3f' % (best_amb_seed, best_amb_gap))
assert best_role_gap > 0.2 and best_amb_gap > 0.2

print('\nCONCLUSION: with no fixed estimand, observable, or estimator, the role-vs-ambition')
print('question is unidentified (Part 1) or seed-determined (Parts 2-3); the lab-confirmation')
print('stage of tier3_hybrid_lab cannot apply to a legislative-behavior question, so the')
print('verdict reduces to unconstrained reviewer discretion.')
