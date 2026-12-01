import cmath
import math


def dist_c(a: complex, b: complex) -> float:
    return abs(a - b)


def in_D1(z1: complex) -> bool:
    return dist_c(z1, -1.0 + 0j) < 0.40


def in_B1(z1: complex) -> bool:
    return dist_c(z1, -0.7 + 0j) < 0.05


def in_A1(z2: complex) -> bool:
    return 1.2 < abs(z2) < 1.5


def in_Delta1(z2: complex) -> bool:
    return abs(z2) < 1.5


def in_H1(z1: complex, z2: complex) -> bool:
    return (in_D1(z1) and in_A1(z2)) or (in_B1(z1) and in_Delta1(z2))


def in_D2(z1: complex) -> bool:
    return dist_c(z1, -1.2 + 0j) < 0.38


def in_B2(z1: complex) -> bool:
    return dist_c(z1, -1.5 + 0j) < 0.05


def in_A2(z2: complex) -> bool:
    return 2.0 < abs(z2) < 2.3


def in_Delta2(z2: complex) -> bool:
    return abs(z2) < 2.3


def in_H2(z1: complex, z2: complex) -> bool:
    return (in_D2(z1) and in_A2(z2)) or (in_B2(z1) and in_Delta2(z2))


def gamma(t: float) -> tuple[complex, complex]:
    if t <= 1.0:
        return (-1.0 + 0j, complex(1.35 + 0.30 * t, 0.0))
    if t <= 2.0:
        s = t - 1.0
        return (-cmath.exp(2j * math.pi * s), complex(1.65 + 0.20 * s, 0.0))
    s = t - 2.0
    return (-1.0 + 0j, complex(1.85 + 0.30 * s, 0.0))


def log_branch_H1(z1: complex) -> complex:
    theta = math.pi + math.atan2(-z1.imag, -z1.real)
    return complex(math.log(abs(z1)), theta)


def log_branch_H2(z1: complex) -> complex:
    theta = 3.0 * math.pi + math.atan2(-z1.imag, -z1.real)
    return complex(math.log(abs(z1)), theta)


def cauchy_disk_center_z2(func_z2, radius: float, n_pts: int = 128) -> complex:
    total = 0j
    for k in range(n_pts):
        phi = 2.0 * math.pi * k / n_pts
        zeta = radius * cmath.exp(1j * phi)
        total += func_z2(zeta)
    return total / n_pts


def probe_poly(z1: complex, z2: complex) -> complex:
    return (z1 ** 3) * (z2 ** 2) + 2.0 * z1 - 5.0


def main() -> None:
    # 1. Verify Hartogs figures H1 and H2 are strictly disjoint in C^2
    gap_D1_B2 = abs(-1.0 - (-1.5)) - (0.40 + 0.05)
    gap_D2_B1 = abs(-1.2 - (-0.7)) - (0.38 + 0.05)
    gap_A1_A2 = 2.0 - 1.5
    assert gap_D1_B2 > 0.0 and gap_D2_B1 > 0.0 and gap_A1_A2 > 0.0

    # 2. Verify bridge T (t in [1, 2], tube radius r=0.02) stays disjoint from H1 and H2
    r_tube = 0.02
    bridge_disjoint = True
    for i in range(201):
        t = 1.0 + i / 200.0
        z1, z2 = gamma(t)
        for dz1 in (0j, r_tube, -r_tube, 1j * r_tube, -1j * r_tube):
            for dz2 in (0j, r_tube, -r_tube, 1j * r_tube, -1j * r_tube):
                if in_H1(z1 + dz1, z2 + dz2) or in_H2(z1 + dz1, z2 + dz2):
                    bridge_disjoint = False
    assert bridge_disjoint, "Middle bridge intersected H1 or H2"

    # 3. Verify analytic continuation of log(z1) along gamma(t) from H1 to H2
    steps = 1000
    prev_z1, _ = gamma(0.0)
    theta_acc = math.pi
    for i in range(1, steps + 1):
        t = 3.0 * i / steps
        cur_z1, _ = gamma(t)
        d_theta = cmath.phase(cur_z1 / prev_z1)
        theta_acc += d_theta
        prev_z1 = cur_z1

    val_end_cont = complex(math.log(abs(prev_z1)), theta_acc)
    val_end_H2 = log_branch_H2(prev_z1)
    assert abs(val_end_cont - val_end_H2) < 1e-12

    # 4. Both Hartogs hulls P1 = D1 x Delta1 and P2 = D2 x Delta2 contain base point (-1, 0)
    base_z1, base_z2 = -1.0 + 0j, 0.0 + 0j
    assert in_D1(base_z1) and in_Delta1(base_z2)
    assert in_D2(base_z1) and in_Delta2(base_z2)

    # 5. Compare polynomial probe (blind to multi-sheeted E(D)) vs holomorphic probe g(z1,z2) = log(z1) + z2^2
    poly_sheet1 = cauchy_disk_center_z2(lambda z2: probe_poly(base_z1, z2), radius=1.35)
    poly_sheet2 = cauchy_disk_center_z2(lambda z2: probe_poly(base_z1, z2), radius=2.15)
    poly_discrepancy = abs(poly_sheet2 - poly_sheet1)

    holo_sheet1 = cauchy_disk_center_z2(lambda z2: log_branch_H1(base_z1) + z2 * z2, radius=1.35)
    holo_sheet2 = cauchy_disk_center_z2(lambda z2: log_branch_H2(base_z1) + z2 * z2, radius=2.15)
    holo_discrepancy = abs(holo_sheet2 - holo_sheet1)

    print("FORM-20985 Spec Audit Repro: Non-Schlicht Envelope vs exact_numeric_verifier")
    print(f"  Disjointness margins (D1-B2, D2-B1, A1-A2): {gap_D1_B2:.2f}, {gap_D2_B1:.2f}, {gap_A1_A2:.2f}")
    print(f"  Bridge T([1,2]) disjoint from H1 U H2: {bridge_disjoint}")
    print(f"  Continued log(-1) from H1 to H2: {val_end_cont.imag:.12f}i (expected 3*pi*i = {3.0 * math.pi:.12f}i)")
    print(f"  Base point (-1, 0) in P1 cap P2: True")
    print(f"  Polynomial probe |P2 - P1| at (-1, 0): {poly_discrepancy:.3e} (false schlicht consistency)")
    print(f"  Holomorphic O(D) probe |g2 - g1| at (-1, 0): {holo_discrepancy:.12f} (exact 2*pi = {2.0 * math.pi:.12f})")
    assert poly_discrepancy < 1e-12
    assert abs(holo_discrepancy - 2.0 * math.pi) < 1e-12


if __name__ == "__main__":
    main()
