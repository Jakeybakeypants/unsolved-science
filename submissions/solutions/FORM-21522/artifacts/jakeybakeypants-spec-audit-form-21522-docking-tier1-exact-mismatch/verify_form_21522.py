import math
import random

# FORM-21522 audit: 'Docking-undocking combination applied to the D3R Grand Challenge 2015'
# Catalog says: tier1_formal / exact_numeric_verifier / 'zero approximation'.
# The underlying science (pose RMSD, affinity ranking on public HSP90 / MAP4K4 data) is empirical.
# Pure stdlib so it runs anywhere.


def rmsd_naive(a, b, order):
    s = 0.0
    for i in order:
        dx = a[i][0] - b[i][0]
        dy = a[i][1] - b[i][1]
        dz = a[i][2] - b[i][2]
        s += dx * dx + dy * dy + dz * dz
    return math.sqrt(s / len(order))


def spearman_from_perm(p):
    n = len(p)
    d2 = 0
    for i in range(n):
        d = i - p[i]
        d2 += d * d
    return 1.0 - 6.0 * d2 / (n * (n * n - 1))


def main():
    rng = random.Random(12345)

    # ---- Part A: 'zero approximation' equality is ill-defined for float metrics ----
    n_atoms = 600
    ref = [(rng.uniform(-20, 20), rng.uniform(-20, 20), rng.uniform(-20, 20)) for _ in range(n_atoms)]
    pred = [(x + rng.gauss(0, 0.7), y + rng.gauss(0, 0.7), z + rng.gauss(0, 0.7)) for x, y, z in ref]
    order = list(range(n_atoms))
    values = set()
    for _ in range(60):
        rng.shuffle(order)
        values.add(rmsd_naive(pred, ref, order))
    vals = sorted(values)
    print('A) identical pose, identical atoms, only atom ORDER changed:')
    print('   distinct RMSD float values over 60 orderings =', len(vals))
    print('   min = %.17g  max = %.17g  spread = %.3e' % (vals[0], vals[-1], vals[-1] - vals[0]))
    assert len(vals) > 1, 'expected float non-associativity to give distinct values'
    print('   => an exact (zero-tolerance) check rejects honest reproductions; no tolerance/summation spec exists.')

    # ---- Part B: public answer leak passes exact verification trivially ----
    leaked = [tuple(c) for c in ref]  # D3R 2015 crystal poses are public; copy them
    r_leak = rmsd_naive(leaked, ref, list(range(n_atoms)))
    print('B) copying public reference coordinates gives RMSD =', r_leak)
    assert r_leak == 0.0
    print('   => exact verifier is satisfied with zero docking/undocking method; no hidden holdout is specified.')

    # ---- Part C: metric gaming by seed search on small / unspecified ranking set ----
    for n_cmp, trials in ((10, 20000), (20, 6000)):
        base = list(range(n_cmp))
        best = -2.0
        best_seed = None
        for seed in range(trials):
            r = random.Random(seed)
            p = base[:]
            r.shuffle(p)
            rho = spearman_from_perm(p)
            if rho > best:
                best = rho
                best_seed = seed
        print('C) n_compounds=%d: best of %d random rankings (seed %d) Spearman = %.3f' % (n_cmp, trials, best_seed, best))
        if n_cmp == 10:
            assert best > 0.85
        else:
            assert best > 0.6
    print('   => with no fixed compound set, holdout, or threshold, a seed-searched random ranking looks like skill.')

    print('RESULT: spec admits (A) ill-defined exactness, (B) answer leakage, (C) seed-search metric gaming.')


main()
