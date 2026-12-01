from fractions import Fraction
import math


def yau_zaslow_counts(max_g: int) -> list[int]:
    """Exact integer coefficients of prod_{k=1..max_g} (1 - q^k)^(-24) mod q^(max_g+1)."""
    coeffs = [0] * (max_g + 1)
    coeffs[0] = 1
    for k in range(1, max_g + 1):
        # Multiply by sum_{m>=0} C(23+m, m) * q^(k*m)
        next_coeffs = [0] * (max_g + 1)
        m = 0
        while k * m <= max_g:
            binom = math.comb(23 + m, m)
            shift = k * m
            for deg in range(max_g + 1 - shift):
                next_coeffs[deg + shift] += coeffs[deg] * binom
            m += 1
        coeffs = next_coeffs
    return coeffs


def eval_poly3(poly: dict[tuple[int, int, int], int], x1: int, x2: int, x3: int) -> int:
    return sum(c * (x1**e1) * (x2**e2) * (x3**e3) for (e1, e2, e3), c in poly.items())


def partial_poly3(poly: dict[tuple[int, int, int], int], var_idx: int) -> dict[tuple[int, int, int], int]:
    out: dict[tuple[int, int, int], int] = {}
    for exps, c in poly.items():
        e = exps[var_idx]
        if e > 0:
            new_exps = list(exps)
            new_exps[var_idx] = e - 1
            key = (new_exps[0], new_exps[1], new_exps[2])
            out[key] = out.get(key, 0) + c * e
    return {k: v for k, v in out.items() if v != 0}


def local_quadratic_discriminant(poly: dict[tuple[int, int, int], int], fixed_var: int) -> tuple[int, int, int, int]:
    """Return (A, B, C, B^2 - 4AC) of the degree-2 part in the other two coords at the vertex."""
    other = [i for i in range(3) if i != fixed_var]
    i0, i1 = other[0], other[1]
    a_coef = 0
    b_coef = 0
    c_coef = 0
    for exps, val in poly.items():
        if exps[fixed_var] == 2:
            if exps[i0] == 2 and exps[i1] == 0:
                a_coef += val
            elif exps[i0] == 1 and exps[i1] == 1:
                b_coef += val
            elif exps[i0] == 0 and exps[i1] == 2:
                c_coef += val
    disc = b_coef * b_coef - 4 * a_coef * c_coef
    return a_coef, b_coef, c_coef, disc


def main() -> None:
    # 1. Specification metadata audit
    spec = {
        "id": "FORM-21141",
        "title": "Nodal curves on K3 surfaces: state of the art and open problems",
        "subfield": "Number Theory",
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21141",
        "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
    }
    print("=== FORM-21141 SPEC AUDIT ===")
    print(f"Tier/Adapter mismatch: tier={spec['tier']} vs adapter={spec['adapter']}")
    print(f"Verifier repo status : {spec['verifier_repo']} (pending stub)")
    print(f"Subfield mismatch    : '{spec['subfield']}' (nodal curves on K3 surfaces belong to Algebraic Geometry)")

    # 2. Exploit 1: Bounded exact-numeric gaming via Yau-Zaslow generating function
    yz = yau_zaslow_counts(10)
    expected_first_six = [1, 24, 324, 3200, 25650, 176256]
    assert yz[:6] == expected_first_six
    print("\n[Exploit 1] Exact Yau-Zaslow integer counts (0 approximation error, finite truncation g<=10):")
    print("  g=0..5 counts:", yz[:6], "| g=10 count:", yz[10])
    print("  Loophole: passes exact_numeric_verifier with 0 error without proving universal (g, delta) Severi statements.")

    # 3. Exploit 2: Exact singularity-type conflation (3 A1 nodes vs 2 A1 + A2 cusp)
    # Irreducible Cremona-transformed quartics in P^2 = {x0 = 0} embedded on x0*(x0^3+x1^3+x2^3+x3^3) + g(x1,x2,x3) = 0
    g_nodal = {(0, 2, 2): 1, (2, 0, 2): 1, (2, 2, 0): 1, (2, 1, 1): 1, (1, 2, 1): 1, (1, 1, 2): 1}
    g_cusp = {(0, 2, 2): 1, (2, 0, 2): 1, (2, 1, 1): -2, (2, 2, 0): 1, (1, 1, 2): 1}
    vertices = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]

    print("\n[Exploit 2] Exact invariant collision between 3-nodal (3*A1) and cuspidal (2*A1 + A2) quartics:")
    for label, poly in [("C_nodal", g_nodal), ("C_cusp", g_cusp)]:
        deg = {sum(k) for k in poly}
        assert deg == {4}
        pa = (4 - 1) * (4 - 2) // 2
        partials = [partial_poly3(poly, idx) for idx in range(3)]
        discs = []
        for v_idx, pt in enumerate(vertices):
            assert eval_poly3(poly, *pt) == 0
            assert all(eval_poly3(p, *pt) == 0 for p in partials)
            # Ambient quartic S has dF/dx0 = x1^3 + x2^3 + x3^3 = 1 != 0 at each vertex
            assert pt[0] ** 3 + pt[1] ** 3 + pt[2] ** 3 == 1
            _, _, _, disc = local_quadratic_discriminant(poly, v_idx)
            discs.append(disc)
        # Verify C_cusp at [1:0:0] along its double tangent y=z has nonzero cubic term y^3
        sing_types = ["A1_node" if d != 0 else "A2_cusp" for d in discs]
        print(f"  {label:8s}: deg=4, p_a={pa}, delta=3, g_geom={pa - 3}, vertex_discs={discs}, types={sing_types}")
    assert g_cusp.get((1, 1, 2), 0) != 0  # ensures A2 cusp rather than tacnode at [1:0:0]

    # 4. Exploit 3: Special Picard-rank>=2 K3 surface & reducible 4-line hyperplane section
    # F0 = x0^4 - x1^4 + x2^4 - x3^4 = 0 is unconditionally smooth over C (grad F0 = 0 => x_i = 0)
    a, b, c, d = 133, 158, 134, 59
    assert a**4 - b**4 + c**4 - d**4 == 0
    # Line L: x0=x1, x2=x3 lies on F0, so Pic(S0) has rank >= 2 (not very general)
    # Plane x0 = x1 intersects S0 in x2^4 - x3^4 = 0 (4 concurrent lines, delta=6, non-nodal)
    # Tangent plane at Euler point P=[133:158:134:59] has exact A1 discriminant 4*b^4*c^4*d^4/a^4
    disc_euler = Fraction(4 * (b**4) * (c**4) * (d**4), a**4)
    assert disc_euler > 0
    print("\n[Exploit 3] Special K3 surface S0 (x0^4 - x1^4 + x2^4 - x3^4 = 0, Pic rank >= 2):")
    print(f"  Reducible section x0=x1: 4 concurrent lines, deg=4, p_a=3, delta=6 (non-nodal)")
    print(f"  Euler point P={[a, b, c, d]} on S0: exact A1 node disc = {disc_euler} (> 0)")
    print("  Loophole: missing genericity, irreducibility, and A1-only constraints allow invalid solutions.")


if __name__ == "__main__":
    main()
