from collections import Counter
from math import sqrt

# Two conventional cubic cells per axis. Oxygen coordinates use units
# of one quarter of a conventional cell edge. Hydrogen uses finer units.
L = 8
M = 4 * L
D = ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1))
A = {(x, y, z) for x in range(0, L, 2) for y in range(0, L, 2)
     for z in range(0, L, 2) if (x + y + z) % 4 == 0}

def neighbor(a, d):
    return tuple((x + v) % L for x, v in zip(a, d))

B = {neighbor(a, D[0]) for a in A}
assert len(A) == len(B) == 32 and not (A & B)
O = {tuple(4 * x for x in a) for a in A | B}

def positions(alternate):
    near = Counter()
    degree = Counter()
    hydrogens = set()
    for a in A:
        flip = alternate and a[1] % 4 == 2
        for j, d in enumerate(D):
            b = neighbor(a, d)
            assert b in B
            degree[a] += 1
            degree[b] += 1
            near_a = (j < 2) != flip
            near[a if near_a else b] += 1
            t = 1 if near_a else 3
            hydrogens.add(tuple((4 * x + t * v) % M for x, v in zip(a, d)))
    assert set(degree) == set(near) == A | B
    assert set(degree.values()) == {4} and set(near.values()) == {2}
    assert len(hydrogens) == 128 and not (hydrogens & O)
    return hydrogens

# Exact coefficients in Z[z] modulo z^16 + 1, with z a primitive
# 32nd root of unity. The reflection index is in supercell units.
def add(poly, exponent, weight):
    e = exponent % 32
    poly[e % 16] += weight if e < 16 else -weight

def amplitude(points):
    poly = [0] * 16
    for x, y, z in points:
        add(poly, 4 * x + 2 * y, 1)
    return poly

def intensity(poly):
    result = [0] * 16
    for i, a in enumerate(poly):
        for j, b in enumerate(poly):
            add(result, i - j, a * b)
    return result

H0, H1 = positions(False), positions(True)
assert len(H0 - H1) == len(H1 - H0) == 64
assert amplitude(O) == amplitude(H0) == [0] * 16
expected = [0] * 16
expected[0], expected[4], expected[12] = 2048, -1024, 1024
assert intensity(amplitude(H1)) == expected
print('Identical oxygen sites:', len(O))
print('Each model: 128 hydrogen sites, one per bond and two near each oxygen')
print('Hydrogen sites moved between models:', len(H0 - H1))
print('Oxygen-only intensities coincide at every reflection (same coordinates).')
print('At supercell reflection (4, 2, 0), oxygen amplitude is exactly zero.')
print('Unit hydrogen scattering intensities: 0 vs 1024*(2-sqrt(2))')
print(f'Nonzero intensity for scale: {1024 * (2 - sqrt(2)):.6f}')
