import itertools


def d_roots(n):
    """Root system D_n: all vectors with exactly two nonzero entries, each +-1. Integer coordinates only."""
    out = []
    for i, j in itertools.combinations(range(n), 2):
        for si in (1, -1):
            for sj in (1, -1):
                v = [0] * n
                v[i], v[j] = si, sj
                out.append(tuple(v))
    return out


def naive_exact_verifier(vecs):
    """What an 'exact_numeric_verifier with zero approximation' for this spec can check:
    a finite configuration of equal-norm distinct integer vectors, with pairwise
    angle >= 60 degrees (2*<u,v> <= |u|^2), using exact integer arithmetic.
    Note: the spec supplies no dimension, no target value, and no upper-bound certificate."""
    if len(set(vecs)) != len(vecs):
        return False, 'duplicate points'
    norms = {sum(c * c for c in v) for v in vecs}
    if len(norms) != 1:
        return False, 'unequal norms'
    N = norms.pop()
    for u, v in itertools.combinations(vecs, 2):
        if 2 * sum(a * b for a, b in zip(u, v)) > N:
            return False, 'angle < 60 degrees'
    return True, len(vecs)


# Published bounds on the true kissing number (lower, upper)
KNOWN = {3: (12, 12), 4: (24, 24), 5: (40, 44), 6: (72, 77), 7: (126, 134)}
EXCLUDED = {1, 2, 3, 4, 8, 24}

print('Exact-arithmetic verifier applied to D_n root configurations:')
for n in (3, 4, 5, 6, 7):
    ok, info = naive_exact_verifier(d_roots(n))
    lo, hi = KNOWN[n]
    tag = 'EXCLUDED by title (already solved)' if n in EXCLUDED else 'in-scope dimension'
    print(f'  dim {n}: accepted={ok}, points={info}, published range k({n}) in [{lo},{hi}], {tag}')

ok5, c5 = naive_exact_verifier(d_roots(5))
assert ok5 and c5 == 40
ok3, c3 = naive_exact_verifier(d_roots(3))
assert ok3 and c3 == 12

print()
print('RESULT 1: A 40-point D5 configuration passes the spec\'s criterion ('
      '"exact algebraic/numeric verification with zero approximation") in an in-scope dimension, '
      'but 40 <= k(5) <= 44 is still open. The check does not resolve the problem.')
print('RESULT 2: The same verifier accepts dimension-3 and dimension-4 configurations, '
      'which the title excludes. The spec has no dimension field or rule to reject them.')
print('RESULT 3: The spec has no target (which dimension? exact value? improved bound?) '
      'and no upper-bound certificate requirement, so verification cannot distinguish '
      'a trivial known lower bound from a real solution.')
