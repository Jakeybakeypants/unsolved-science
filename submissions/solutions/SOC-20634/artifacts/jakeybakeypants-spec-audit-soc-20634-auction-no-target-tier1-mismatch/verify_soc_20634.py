from fractions import Fraction as F

# SOC-20634: 'Equilibria existence and characterization in auctions' (survey).
# Spec: tier1_formal + exact_numeric_verifier, 'exact verification with zero approximation'.
# The spec names no auction format, information structure, strategy space, tie-breaking
# rule, or target claim. Two consequences are demonstrated below.

# ---------- Demo 1: a textbook result passes the criteria as a 'verified' exact claim ----------
def sp_payoff(v, b, other, tie='random'):
    if b > other:
        return v - other
    if b == other:
        return (v - other) / 2
    return F(0)

vals = [F(k, 4) for k in range(5)]
bids = [F(k, 8) for k in range(17)]
checks = 0
ok = True
for v in vals:
    for o in bids:
        truth = sp_payoff(v, v, o)
        for b in bids:
            checks += 1
            if sp_payoff(v, b, o) > truth:
                ok = False
print('Demo1: second-price truthful bidding is weakly dominant, exact Fractions,',
      checks, 'checks, all pass =', ok)
assert ok
print('  -> zero-approximation exact check passes, yet this is a 1961 textbook result, not an open question.')

# ---------- Demo 2: exact finite-grid 'existence' depends on unspecified grid/tie rule ----------
# First-price auction, complete information, values v1=1, v2=1/2.
V = (F(1), F(1, 2))

def payoff(i, bi, bj, rule):
    if bi > bj:
        return V[i] - bi
    if bi < bj:
        return F(0)
    if rule == 'random':
        return (V[i] - bi) / 2
    if rule == 'favor1':
        return V[i] - bi if i == 0 else F(0)
    if rule == 'favor2':
        return V[i] - bi if i == 1 else F(0)

def pure_ne(N, rule):
    grid = [F(k, N) for k in range(N + 1)]
    res = []
    for b1 in grid:
        for b2 in grid:
            u1 = payoff(0, b1, b2, rule)
            u2 = payoff(1, b2, b1, rule)
            if all(payoff(0, d, b2, rule) <= u1 for d in grid) and \
               all(payoff(1, d, b1, rule) <= u2 for d in grid):
                res.append((b1, b2))
    return res

for N in (4, 8, 16, 32):
    row = {}
    for rule in ('random', 'favor1', 'favor2'):
        row[rule] = len(pure_ne(N, rule))
    print('Demo2: grid step 1/%d pure-NE counts by tie rule:' % N, row)
    assert row['random'] > 0  # exact finite-grid 'existence' holds for every resolution

ne = pure_ne(32, 'random')
print('  sample random-tie grid NE (b1,b2) at N=32:', [(str(a), str(b)) for a, b in ne[:3]])
print('  bidder-1 payoff in these grid NE:', sorted({str(payoff(0, a, b, 'random')) for a, b in ne})[:3])

# Continuum: the limiting profile (1/2,1/2) under random ties is NOT an equilibrium.
tie_payoff = payoff(0, F(1, 2), F(1, 2), 'random')  # 1/4
for eps in (F(1, 10), F(1, 100), F(1, 10**6)):
    dev = payoff(0, F(1, 2) + eps, F(1, 2), 'random')
    assert dev > tie_payoff
    print('  continuum deviation to 1/2+%s: %s > tie payoff %s' % (eps, dev, tie_payoff))
print('Conclusion: exact grid checks certify an equilibrium for every resolution, but the continuum')
print('random-tie game has no pure NE; existence flips with the unspecified tie rule/strategy space.')
print('The exact_numeric_verifier therefore cannot decide an existence/characterization claim without a fixed target.')
