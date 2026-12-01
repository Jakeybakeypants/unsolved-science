import itertools
import math
from fractions import Fraction


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def dist_sq(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b))


def mat_vec(mat, v):
    return tuple(sum(row[j] * v[j] for j in range(len(v))) for row in mat)


def is_orthogonal_float(mat, tol=1e-11):
    n = len(mat)
    for i in range(n):
        for j in range(n):
            val = sum(mat[k][i] * mat[k][j] for k in range(n))
            target = 1.0 if i == j else 0.0
            if abs(val - target) > tol:
                return False
    return True


def is_orthogonal_exact(mat):
    n = len(mat)
    for i in range(n):
        for j in range(n):
            val = sum(mat[k][i] * mat[k][j] for k in range(n))
            target = Fraction(1) if i == j else Fraction(0)
            if val != target:
                return False
    return True


def verify_polytope_float(name, verts, gens, expected_degree, tol=1e-9):
    n = len(verts)
    r2_list = [dot(v, v) for v in verts]
    r2_ref = r2_list[0]
    assert all(abs(r2 - r2_ref) < tol for r2 in r2_list), f"{name}: not spherical"

    min_d2 = min(dist_sq(verts[0], verts[j]) for j in range(1, n))
    assert abs(min_d2 - 1.0) < tol, f"{name}: unit edge check failed ({min_d2})"

    for i in range(n):
        deg = sum(1 for j in range(n) if i != j and abs(dist_sq(verts[i], verts[j]) - 1.0) < tol)
        assert deg == expected_degree, f"{name}: degree mismatch at vertex {i}: {deg} vs {expected_degree}"
        too_close = sum(1 for j in range(n) if i != j and dist_sq(verts[i], verts[j]) < 1.0 - tol)
        assert too_close == 0, f"{name}: non-edge closer than unit length"

    for g in gens:
        assert is_orthogonal_float(g), f"{name}: generator not orthogonal"
        for v in verts:
            tv = mat_vec(g, v)
            assert any(dist_sq(tv, w) < tol * tol for w in verts), f"{name}: generator does not preserve vertices"

    visited = {0}
    queue = [0]
    while queue:
        idx = queue.pop(0)
        for g in gens:
            tv = mat_vec(g, verts[idx])
            for k, w in enumerate(verts):
                if dist_sq(tv, w) < tol * tol:
                    if k not in visited:
                        visited.add(k)
                        queue.append(k)
                    break
    assert len(visited) == n, f"{name}: not vertex-transitive ({len(visited)}/{n})"

    spectrum = tuple(sorted(round(math.sqrt(dist_sq(verts[0], w)), 6) for w in verts))
    return (expected_degree, n, spectrum)


def verify_polytope_exact(name, verts, gens, expected_degree):
    n = len(verts)
    r2_ref = dot(verts[0], verts[0])
    assert all(dot(v, v) == r2_ref for v in verts), f"{name}: not exact spherical"
    min_d2 = min(dist_sq(verts[0], verts[j]) for j in range(1, n))
    for i in range(n):
        deg = sum(1 for j in range(n) if i != j and dist_sq(verts[i], verts[j]) == min_d2)
        assert deg == expected_degree, f"{name}: exact degree mismatch"
        assert all(dist_sq(verts[i], verts[j]) >= min_d2 for j in range(n) if i != j)
    vert_set = set(verts)
    for g in gens:
        assert is_orthogonal_exact(g), f"{name}: exact generator not orthogonal"
        assert all(mat_vec(g, v) in vert_set for v in verts), f"{name}: vertex set not preserved"
    visited = {verts[0]}
    queue = [verts[0]]
    while queue:
        cur = queue.pop(0)
        for g in gens:
            nxt = mat_vec(g, cur)
            if nxt not in visited:
                visited.add(nxt)
                queue.append(nxt)
    assert len(visited) == n, f"{name}: exact transitivity failed"
    return min_d2, r2_ref


def build_family_a(p, q):
    rp = 1.0 / (2.0 * math.sin(math.pi / p))
    rq = 1.0 / (2.0 * math.sin(math.pi / q))
    verts = []
    for j in range(p):
        ux = rp * math.cos(2.0 * math.pi * j / p)
        uy = rp * math.sin(2.0 * math.pi * j / p)
        for ell in range(q):
            wx = rq * math.cos(2.0 * math.pi * ell / q)
            wy = rq * math.sin(2.0 * math.pi * ell / q)
            for z in (-0.5, 0.5):
                verts.append((ux, uy, wx, wy, z))
    cp, sp = math.cos(2.0 * math.pi / p), math.sin(2.0 * math.pi / p)
    cq, sq = math.cos(2.0 * math.pi / q), math.sin(2.0 * math.pi / q)
    gens = [
        [[cp, -sp, 0.0, 0.0, 0.0], [sp, cp, 0.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 0.0, 1.0]],
        [[1.0, 0.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0, 0.0], [0.0, 0.0, cq, -sq, 0.0], [0.0, 0.0, sq, cq, 0.0], [0.0, 0.0, 0.0, 0.0, 1.0]],
        [[1.0, 0.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 0.0, -1.0]],
    ]
    return verts, gens


def build_family_b(p, q):
    rp = 1.0 / (2.0 * math.sin(math.pi / p))
    rq = 1.0 / (2.0 * math.sin(math.pi / q))
    h = math.sqrt(1.0 - 1.0 / (4.0 * (math.cos(math.pi / (2.0 * p)) ** 2)))
    verts = []
    for s in (0, 1):
        z = (s - 0.5) * h
        for j in range(p):
            theta = (2.0 * math.pi * j + s * math.pi) / p
            ax = rp * math.cos(theta)
            ay = rp * math.sin(theta)
            for ell in range(q):
                wx = rq * math.cos(2.0 * math.pi * ell / q)
                wy = rq * math.sin(2.0 * math.pi * ell / q)
                verts.append((ax, ay, z, wx, wy))
    cp, sp = math.cos(2.0 * math.pi / p), math.sin(2.0 * math.pi / p)
    ch, sh = math.cos(math.pi / p), math.sin(math.pi / p)
    cq, sq = math.cos(2.0 * math.pi / q), math.sin(2.0 * math.pi / q)
    gens = [
        [[cp, -sp, 0.0, 0.0, 0.0], [sp, cp, 0.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 0.0, 1.0]],
        [[ch, -sh, 0.0, 0.0, 0.0], [sh, ch, 0.0, 0.0, 0.0], [0.0, 0.0, -1.0, 0.0, 0.0], [0.0, 0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 0.0, 1.0]],
        [[1.0, 0.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 0.0, cq, -sq], [0.0, 0.0, 0.0, sq, cq]],
    ]
    return verts, gens


def main():
    f0, f1, fn1 = Fraction(0), Fraction(1), Fraction(-1)
    cube5_verts = [tuple(Fraction(c) for c in v) for v in itertools.product((-1, 1), repeat=5)]
    cube5_gens = [
        [[fn1, f0, f0, f0, f0], [f0, f1, f0, f0, f0], [f0, f0, f1, f0, f0], [f0, f0, f0, f1, f0], [f0, f0, f0, f0, f1]],
        [[f0, f1, f0, f0, f0], [f0, f0, f1, f0, f0], [f0, f0, f0, f1, f0], [f0, f0, f0, f0, f1], [f1, f0, f0, f0, f0]],
    ]
    d2_c, r2_c = verify_polytope_exact("5-cube", cube5_verts, cube5_gens, 5)

    oct_pts = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
    sq_pts = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    oct_sq_verts = [tuple(Fraction(c) for c in (o + s)) for o in oct_pts for s in sq_pts]
    oct_sq_gens = [
        [[fn1, f0, f0, f0, f0], [f0, f1, f0, f0, f0], [f0, f0, f1, f0, f0], [f0, f0, f0, f1, f0], [f0, f0, f0, f0, f1]],
        [[f0, f1, f0, f0, f0], [f0, f0, f1, f0, f0], [f1, f0, f0, f0, f0], [f0, f0, f0, f1, f0], [f0, f0, f0, f0, f1]],
        [[f1, f0, f0, f0, f0], [f0, f1, f0, f0, f0], [f0, f0, f1, f0, f0], [f0, f0, f0, fn1, f0], [f0, f0, f0, f0, f1]],
        [[f1, f0, f0, f0, f0], [f0, f1, f0, f0, f0], [f0, f0, f1, f0, f0], [f0, f0, f0, f0, f1], [f0, f0, f0, f1, f0]],
    ]
    d2_os, r2_os = verify_polytope_exact("Octahedron x Square", oct_sq_verts, oct_sq_gens, 6)

    signatures = set()
    fam_a_count = 0
    for p in range(3, 8):
        for q in range(p, 8):
            verts, gens = build_family_a(p, q)
            sig = verify_polytope_float(f"{{p}}x{{q}}x{{}}", verts, gens, 5)
            signatures.add(sig)
            fam_a_count += 1

    fam_b_count = 0
    for p in range(4, 8):
        for q in range(3, 8):
            verts, gens = build_family_b(p, q)
            sig = verify_polytope_float(f"Antiprism({p})x{{{q}}}", verts, gens, 6)
            signatures.add(sig)
            fam_b_count += 1

    total_verified = fam_a_count + fam_b_count
    assert len(signatures) == total_verified, "Duplicate signature detected"

    print("=== MATH-10199 Spec Audit Quantitative Proof ===")
    print(f"Exact rational Fraction check passed: 5-cube (V=32, edge^2={d2_c}, R^2={r2_c})")
    print(f"Exact rational Fraction check passed: Octahedron x Square (V=24, edge^2={d2_os}, R^2={r2_os})")
    print(f"Family A ({{p}} x {{q}} x {{}}): verified {fam_a_count} distinct vertex-transitive uniform 5-polytopes (deg=5)")
    print(f"Family B (Antiprism(p) x {{q}}): verified {fam_b_count} distinct vertex-transitive uniform 5-polytopes (deg=6)")
    print(f"Total pairwise-distinct convex uniform 5-polytopes verified locally: {total_verified}")
    print("Loophole demonstrated:")
    print("  1. Unbounded infinite families ({p}x{q}x{} and Antiprism(p)x{q} for all p,q >= 3)")
    print("     are not excluded or parameterized in the spec, so 'complete set' is undefined for finite payloads.")
    print("  2. An exact_numeric_verifier can validate any finite subset (e.g. 2 exact rational shapes or 35 sample shapes)")
    print("     with zero approximation, yet cannot verify completeness or detect omitted non-Wythoffian polytopes.")
    print("  3. Subfield mismatch: catalog lists Algebra instead of Euclidean/Discrete Geometry.")


if __name__ == "__main__":
    main()
