from collections import Counter
from fractions import Fraction


def check_coplanar(points):
    """Verify exact planarity of 3D points with Fraction coordinates."""
    p0 = points[0]
    # Find three non-collinear points to define plane normal
    normal = None
    for i in range(1, len(points)):
        u = tuple(points[i][k] - p0[k] for k in range(3))
        for j in range(i + 1, len(points)):
            v = tuple(points[j][k] - p0[k] for k in range(3))
            cross = (
                u[1] * v[2] - u[2] * v[1],
                u[2] * v[0] - u[0] * v[2],
                u[0] * v[1] - u[1] * v[0],
            )
            if cross != (Fraction(0), Fraction(0), Fraction(0)):
                normal = cross
                break
        if normal is not None:
            break
    assert normal is not None, "Degenerate face"
    d = sum(normal[k] * p0[k] for k in range(3))
    for p in points:
        assert sum(normal[k] * p[k] for k in range(3)) == d, "Non-coplanar face vertices"
    return normal, d


def poly_area_2d(pts):
    """Exact signed 2D polygon area using shoelace formula."""
    total = Fraction(0)
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        total += x1 * y2 - x2 * y1
    return abs(total) / 2


def build_pierced_cube():
    """Construct exact-coordinate genus-1 pierced cube [-2,2]^3 minus (-1,1)^2 x [-2,2]."""
    coords = {}
    idx = 0
    for z in (-2, 2):
        for s in (2, 1):
            for x, y in ((-s, -s), (s, -s), (s, s), (-s, s)):
                coords[(s, x, y, z)] = idx
                idx += 1
    verts = [None] * idx
    for (_, x, y, z), i in coords.items():
        verts[i] = (Fraction(x), Fraction(y), Fraction(z))

    def ring(s, z):
        return [coords[(s, -s, -s, z)], coords[(s, s, -s, z)], coords[(s, s, s, z)], coords[(s, -s, s, z)]]

    faces = [
        {"name": "top", "loops": [ring(2, 2), ring(1, 2)], "holes": 1},
        {"name": "bottom", "loops": [ring(2, -2), ring(1, -2)], "holes": 1},
    ]
    for s, tag in ((2, "outer"), (1, "tunnel")):
        bot = ring(s, -2)
        top = ring(s, 2)
        for k in range(4):
            k2 = (k + 1) % 4
            faces.append({
                "name": f"{tag}_{k}",
                "loops": [[bot[k], bot[k2], top[k2], top[k]]],
                "holes": 0,
            })
    return verts, faces


def main():
    spec = {
        "id": "MATH-10180",
        "subfield": "Number Theory",
        "scinet_subfield_id": "mathematics__number-theory",
        "source_url": "https://en.wikipedia.org/wiki/List_of_unsolved_problems_in_mathematics#Euclidean_geometry",
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/math-10180",
    }

    print("=== MATH-10180 SPEC AUDIT REPRO ===")
    # 1. Subfield misclassification & missing verifier check
    domain_mismatch = (spec["subfield"] == "Number Theory") and ("#Euclidean_geometry" in spec["source_url"])
    pending_verifier = "pending" in spec["verifier_repo"]
    print(f"[1] Metadata defect: subfield={spec['subfield']!r} vs source={spec['source_url'].split('#')[1]!r} -> mismatch={domain_mismatch}")
    print(f"[1] Pending verifier defect: verifier_repo={spec['verifier_repo']!r} -> pending={pending_verifier}")
    assert domain_mismatch and pending_verifier

    # 2. Exact pierced-cube Euler check vs holyhedron genus bound
    verts, faces = build_pierced_cube()
    edge_counts = Counter()
    vert_deg = Counter()
    chi_faces = 0
    for f in faces:
        all_pts = [verts[v] for loop in f["loops"] for v in loop]
        check_coplanar(all_pts)
        chi_faces += 1 - f["holes"]
        for loop in f["loops"]:
            n = len(loop)
            for i in range(n):
                a, b = loop[i], loop[(i + 1) % n]
                e = (a, b) if a < b else (b, a)
                edge_counts[e] += 1
                vert_deg[a] += 1
                vert_deg[b] += 1

    V = len(verts)
    E = len(edge_counts)
    F = len(faces)
    assert all(c == 2 for c in edge_counts.values()), "Non-manifold edge"
    assert all(d == 6 for d in vert_deg.values()), "Unexpected vertex incidence sum"
    chi_surface = V - E + chi_faces
    genus = Fraction(2 - chi_surface, 2)
    print(f"[2] Exact pierced cube (not a holyhedron): V={V}, E={E}, F={F}, sum(1-h_i)={chi_faces}, chi={chi_surface}, genus={genus}")
    assert (V, E, F, chi_surface, genus) == (16, 24, 10, 0, Fraction(1))

    # For any valid holyhedron (h_i >= 1 for all i): e_i >= 6 => E >= 3F, V <= 2E/3 => g >= 1 + F/2
    hatch_ub = 492
    vinson_ub = 78585
    trivial_combinatorial_lb = 7
    unverified_integer_gap = hatch_ub - trivial_combinatorial_lb + 1
    min_genus_at_hatch = Fraction(1) + Fraction(hatch_ub, 2)
    print(f"[2] Holyhedron bounds: Vinson2000={vinson_ub}, Hatch2003={hatch_ub}, min_genus(F={hatch_ub})={min_genus_at_hatch}")
    print(f"[2] Unverified numeric gap for exact_numeric_verifier: [{trivial_combinatorial_lb}, {hatch_ub}] ({unverified_integer_gap} candidate integers)")

    # 3. Missing non-coplanarity / maximal-face constraint makes F(P) ambiguous
    f1_outer = [(Fraction(0), Fraction(0)), (Fraction(4), Fraction(0)), (Fraction(4), Fraction(4)), (Fraction(0), Fraction(4))]
    f1_hole = [(Fraction(1), Fraction(1)), (Fraction(3), Fraction(1)), (Fraction(3), Fraction(3)), (Fraction(1), Fraction(3))]
    f2_outer = [(Fraction(4), Fraction(0)), (Fraction(8), Fraction(0)), (Fraction(8), Fraction(4)), (Fraction(4), Fraction(4))]
    f2_hole = [(Fraction(5), Fraction(1)), (Fraction(7), Fraction(1)), (Fraction(7), Fraction(3)), (Fraction(5), Fraction(3))]
    merged_outer = [(Fraction(0), Fraction(0)), (Fraction(8), Fraction(0)), (Fraction(8), Fraction(4)), (Fraction(0), Fraction(4))]
    a1 = poly_area_2d(f1_outer) - poly_area_2d(f1_hole)
    a2 = poly_area_2d(f2_outer) - poly_area_2d(f2_hole)
    a_merged = poly_area_2d(merged_outer) - poly_area_2d(f1_hole) - poly_area_2d(f2_hole)
    assert a1 + a2 == a_merged == Fraction(24)
    print(f"[3] Coplanar-merging ambiguity: 2 holed faces (areas {a1}+{a2}) == 1 merged 2-holed face (area {a_merged}) -> delta_F=-1")

    # 4. Missing disjoint-boundary-loop constraint (pinched hole)
    pinch_outer = [(Fraction(0), Fraction(0)), (Fraction(4), Fraction(0)), (Fraction(4), Fraction(4)), (Fraction(0), Fraction(4))]
    pinch_hole = [(Fraction(2), Fraction(0)), (Fraction(3), Fraction(2)), (Fraction(1), Fraction(2))]
    shared_boundary_pts = [p for p in pinch_hole if p[1] == 0 and 0 <= p[0] <= 4]
    hole_area = poly_area_2d(pinch_hole)
    assert len(shared_boundary_pts) == 1 and hole_area == Fraction(2)
    print(f"[4] Pinched-hole ambiguity: hole area={hole_area} > 0, but boundary intersection={shared_boundary_pts} (closed beta_1=1, open interior beta_1=0)")
    print("=== AUDIT CONFIRMED: GENUINE VERIFIER & SPECIFICATION LOOPHOLES ===")


if __name__ == "__main__":
    main()
