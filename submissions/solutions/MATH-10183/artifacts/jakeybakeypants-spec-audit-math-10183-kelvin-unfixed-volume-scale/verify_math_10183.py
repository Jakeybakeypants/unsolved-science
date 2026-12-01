import math
import itertools

print('=== MATH-10183 spec audit: Kelvin / Weaire-Phelan (stdlib only) ===')

# (1) Scale degeneracy: the spec says 'equal-volume cells' but never fixes the common volume V.
print('\n[1] Cubic partition, area per unit volume = 3/L (no fixed cell volume):')
for L in (1.0, 10.0, 1e3, 1e6):
    print(f'    L={L:>10g}  cell volume={L**3:>10.3g}  area/volume={3.0/L:.3e}')
print('    => infimum is 0 unless V is normalised. Planar slabs of infinite volume give exactly 0.')
print('    The statement therefore does not define a scale-invariant objective.')

# helpers
def sub(a, b): return tuple(x - y for x, y in zip(a, b))
def dot(a, b): return sum(x * y for x, y in zip(a, b))
def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def norm(a): return math.sqrt(dot(a, a))

# (2) Kelvin cell: truncated octahedron, permutations of (0,+-1,+-2), edge sqrt(2).
pts = set()
for p in set(itertools.permutations((0, 1, 2))):
    for s in itertools.product((1, -1), repeat=3):
        pts.add(tuple(a * b for a, b in zip(p, s)))
pts = sorted(pts)

# find faces: support planes n.x <= d touching >= 3 vertices (integer candidate normals)
faces = {}
for n in itertools.product(range(-2, 3), repeat=3):
    if n == (0, 0, 0):
        continue
    d = max(dot(n, v) for v in pts)
    on = frozenset(i for i, v in enumerate(pts) if dot(n, v) == d)
    if len(on) >= 3 and on not in faces:
        nn = norm(n)
        faces[on] = (tuple(c / nn for c in n), d / nn)

area_total = 0.0
vol_total = 0.0
sizes = {}
for on, (n, dist) in faces.items():
    vs = [pts[i] for i in on]
    c = tuple(sum(v[k] for v in vs) / len(vs) for k in range(3))
    u = sub(vs[0], c); u = tuple(x / norm(u) for x in u)
    w = cross(n, u)
    vs.sort(key=lambda v: math.atan2(dot(sub(v, c), w), dot(sub(v, c), u)))
    a = 0.0
    for i in range(len(vs)):
        a += dot(n, cross(vs[i], vs[(i + 1) % len(vs)]))
    a = abs(a) / 2.0
    area_total += a
    vol_total += a * dist / 3.0
    sizes[len(on)] = sizes.get(len(on), 0) + 1

edge = math.sqrt(2)
print(f'\n[2] Truncated octahedron: {len(pts)} vertices, faces by size = {sizes}')
print(f'    volume = {vol_total:.6f} (exact 8*sqrt2*a^3 = {8*math.sqrt(2)*edge**3:.6f})')
print(f'    area   = {area_total:.6f} (exact (6+12*sqrt3)*a^2 = {(6+12*math.sqrt(3))*edge**2:.6f})')
norm_area = area_total / vol_total ** (2.0 / 3.0)
print(f'    unit-volume area (flat Kelvin cell) = {norm_area:.5f}   cube = 6.00000')
print('    The ratio is meaningful only after normalising V=1; the spec never says to do this.')

# (3) Dihedral angles of the flat cell: Plateau needs 120 deg at 3-fold edges.
flist = list(faces.items())
angles = set()
for (v1, (n1, _)), (v2, (n2, _)) in itertools.combinations(flist, 2):
    if len(v1 & v2) == 2:
        ang = 180.0 - math.degrees(math.acos(max(-1.0, min(1.0, dot(n1, n2)))))
        angles.add((min(len(v1), len(v2)), max(len(v1), len(v2)), round(ang, 3)))
print('\n[3] Interior dihedral angles of flat Kelvin cell (face sizes, angle in degrees):')
for t in sorted(angles):
    print('   ', t)
print('    Plateau requires 120 deg at 3-fold edges; flat cell gives 109.47 / 125.26.')
print('    => true minimisers need curved faces; "exact algebraic/numeric verification with zero')
print('       approximation" cannot certify Kelvin/Weaire-Phelan areas, and no finite exact')
print('       computation can certify a global lower bound (optimality) over all partitions of R^3.')

assert len(pts) == 24 and len(faces) == 14
assert abs(vol_total - 32) < 1e-9
assert abs(area_total - (12 + 24 * math.sqrt(3))) < 1e-9
assert abs(norm_area - 5.3147) < 1e-3
assert not any(abs(t[2] - 120) < 1 for t in angles)
print('\nRESULT: objective unnormalised (inf = 0), and the verifier criteria are unsatisfiable for optimality.')
