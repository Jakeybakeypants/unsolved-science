from fractions import Fraction
from math import gcd

# MATH-10112 spec audit.
# The statement says: 'canonical bundle of a projective variety with klt singularities is nef => semiample'.
# On a singular variety K_X is only a Weil divisor class. 'Nef' and 'semiample' only make sense when K_X is
# Q-Cartier. The spec never states this hypothesis (or the field, or pairs (X,D)).
# Concrete witness: normal projective toric 3-folds whose vertex singularity is the cone over P1xP1
# embedded by O(a,b). K_X is Q-Cartier there iff a == b.

def prim(v):
    g = 0
    for x in v:
        g = gcd(g, abs(x))
    return tuple(x // g for x in v)

def solvable(A, b):
    # exact Gaussian elimination over Q: is A m = b consistent?
    M = [[Fraction(x) for x in row] + [Fraction(bb)] for row, bb in zip(A, b)]
    rows, cols = len(M), len(A[0])
    r = 0
    for c in range(cols):
        p = None
        for i in range(r, rows):
            if M[i][c] != 0:
                p = i
                break
        if p is None:
            continue
        M[r], M[p] = M[p], M[r]
        M[r] = [x / M[r][c] for x in M[r]]
        for i in range(rows):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                M[i] = [x - f * y for x, y in zip(M[i], M[r])]
        r += 1
    for i in range(r, rows):
        if all(x == 0 for x in M[i][:cols]) and M[i][cols] != 0:
            return False
    return True

def cone_is_Q_Gorenstein(a, b):
    # sigma^vee = cone over rectangle [0,a]x[0,b] at height 1; facet normals = ray generators v_i of sigma
    rays = [prim((1, 0, 0)), prim((-1, 0, a)), prim((0, 1, 0)), prim((0, -1, b))]
    # K_X = -sum D_i is Q-Cartier iff exists m in Q^3 with <m, v_i> = -1 for all i
    return rays, solvable([list(v) for v in rays], [-1] * len(rays))

print('Part A: is K_X Q-Cartier for the cone over P1xP1 with O(a,b)?')
bad = []
for a, b in [(1, 1), (2, 2), (3, 3), (1, 2), (1, 3), (2, 3), (2, 5)]:
    rays, ok = cone_is_Q_Gorenstein(a, b)
    print(f'  (a,b)=({a},{b}) rays={rays} K_X Q-Cartier: {ok}')
    assert ok == (a == b)
    if not ok:
        bad.append((a, b))
print('Normal projective toric 3-folds where the statement is ill-posed (K_X not Q-Cartier):', bad)
assert len(bad) > 0

# Part B: a finite 'exact, zero-approximation' check satisfies the stated verification criteria
# yet is mathematically irrelevant to the universally quantified conjecture.
print('\nPart B: finite exact checks on smooth curves (klt, K_X Cartier):')
checked = 0
for g in range(1, 201):
    deg = 2 * g - 2
    assert deg >= 0  # K nef
    # g=1: K trivial; g>=2: K ample -> semiample
    checked += 1
print(f'  verified exactly nef => semiample for genus 1..200 ({checked} cases); proves nothing about the conjecture.')
print('RESULT: spec omits Q-Cartier/field/pair hypotheses, and exact_numeric_verifier cannot certify a universal claim.')
