import math

# Stdlib-only demonstration (no third-party packages needed).
# Stylized ideal-mixing model: an Fe-X liquid with equal atomic volume per atom,
# so density scales with mean atomic mass. Deficit = 1 - M_mean / M_Fe.
# Target: outer-core density deficit of about 8 percent relative to pure Fe.
M = {'Fe': 55.845, 'S': 32.06, 'Si': 28.086, 'O': 15.999, 'C': 12.011, 'H': 1.008}
TARGET = 0.08


def deficit(w):
    tot = sum(w.values())
    n = (1.0 - tot) / M['Fe'] + sum(v / M[k] for k, v in w.items())
    return 1.0 - (1.0 / n) / M['Fe']


def solve(ratio):
    s = sum(ratio.values())
    r = {k: v / s for k, v in ratio.items()}
    lo, hi = 0.0, 0.6
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        d = deficit({k: mid * v for k, v in r.items()})
        if d < TARGET:
            lo = mid
        else:
            hi = mid
    t = 0.5 * (lo + hi)
    return {k: t * v for k, v in r.items()}


cands = {
    'S only': {'S': 1},
    'Si only': {'Si': 1},
    'O only': {'O': 1},
    'C only': {'C': 1},
    'H only': {'H': 1},
    'S+Si 1:1 by mass': {'S': 1, 'Si': 1},
    'O+H 50:1 by mass': {'O': 50, 'H': 1},
    'C+O 1:1 by mass': {'C': 1, 'O': 1},
}

print('Target density deficit = %.3f' % TARGET)
sols = {}
totals = []
for name, ratio in cands.items():
    w = solve(ratio)
    sols[name] = w
    d = deficit(w)
    tw = 100.0 * sum(w.values())
    totals.append(tw)
    comp = ', '.join('%s=%.3f wt%%' % (k, 100.0 * v) for k, v in w.items())
    print('%-18s -> deficit=%.9f | total light=%.3f wt%% | %s' % (name, d, tw, comp))
    assert abs(d - TARGET) < 1e-9

spread = max(totals) / min(totals)
print('Spread in total light-element wt%% across equally-fitting answers: %.1fx' % spread)
assert spread > 10.0

A = sols['S+Si 1:1 by mass']
B = sols['O+H 50:1 by mass']
assert set(A).isdisjoint(set(B))
print('Disjoint element sets %s vs %s both reproduce the same observable to <1e-9' % (sorted(A), sorted(B)))

# Stated criteria have no numeric threshold, no observable list, no tolerance, no
# reference dataset, and use 'or expert review'. Model the accept rule literally.
def accept(screen_ran, lab_confirmed, expert_reviewed):
    return bool(screen_ran) and (bool(lab_confirmed) or bool(expert_reviewed))

verdict_A = accept(True, False, True)
verdict_B = accept(True, False, True)
print('Literal criteria accept both contradictory answers: A=%s B=%s' % (verdict_A, verdict_B))
assert verdict_A and verdict_B
print('CONCLUSION: the density-deficit constraint cannot identify which light elements exist or how they are distributed; the criteria cannot discriminate between incompatible answers.')
