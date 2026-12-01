from fractions import Fraction
import math


def u_radial_blindspot(x: Fraction, y: Fraction) -> Fraction:
    """Smooth positive polynomial on B_1 vanishing on boundary that passes
    exact radial symmetry on all 16 cardinal, diagonal, and (3,4,5) rays
    while breaking continuous radial symmetry.
    """
    r2 = x * x + y * y
    base = 1 - r2
    angular_mask = (
        (x * x)
        * (y * y)
        * ((x * x - y * y) ** 2)
        * (((4 * x) ** 2 - (3 * y) ** 2) ** 2)
        * (((3 * x) ** 2 - (4 * y) ** 2) ** 2)
    )
    return base * (1 + Fraction(1000) * angular_mask)


def main() -> None:
    print("=== FORM-20451 Spec Audit Repro ===")

    # 1. Exact-rational collocation blind spot on radius r = 1/2 (r^2 = 1/4)
    r = Fraction(1, 2)
    probe_rays = [
        ("axis +x", r, Fraction(0)),
        ("axis +y", Fraction(0), r),
        ("axis -x", -r, Fraction(0)),
        ("axis -y", Fraction(0), -r),
        ("pythagorean (3,4)", Fraction(3, 10), Fraction(4, 10)),
        ("pythagorean (4,3)", Fraction(4, 10), Fraction(3, 10)),
        ("pythagorean (-3,4)", Fraction(-3, 10), Fraction(4, 10)),
        ("pythagorean (3,-4)", Fraction(3, 10), Fraction(-4, 10)),
    ]
    probe_vals = [u_radial_blindspot(x, y) for _, x, y in probe_rays]
    max_probe_diff = max(abs(v - probe_vals[0]) for v in probe_vals)

    # Off-ray rational point on exact same circle r = 1/2: (5/26)^2 + (12/26)^2 = 1/4
    x_off, y_off = Fraction(5, 26), Fraction(12, 26)
    assert x_off * x_off + y_off * y_off == Fraction(1, 4)
    val_off = u_radial_blindspot(x_off, y_off)
    true_asymmetry = val_off - probe_vals[0]

    # Verify exact boundary condition on rational unit-circle points
    boundary_pts = [
        (Fraction(1), Fraction(0)),
        (Fraction(3, 5), Fraction(4, 5)),
        (Fraction(5, 13), Fraction(12, 13)),
    ]
    max_boundary_res = max(abs(u_radial_blindspot(x, y)) for x, y in boundary_pts)

    print("[1] Exact-rational radial symmetry collocation exploit (r = 1/2):")
    print(f"    Tested rational rays count     : {len(probe_rays)}")
    print(f"    Exact max discrepancy on rays  : {max_probe_diff} (passes exact check)")
    print(f"    Exact boundary residual on dB1 : {max_boundary_res}")
    print(f"    u(1/2, 0)                      : {probe_vals[0]} ({float(probe_vals[0]):.6f})")
    print(f"    u(5/26, 12/26)                 : {float(val_off):.6f} (exact > 0)")
    print(f"    Hidden radial asymmetry        : {float(true_asymmetry):.6f}")
    assert max_probe_diff == 0
    assert max_boundary_res == 0
    assert true_asymmetry > Fraction(2)

    # 2. Unconstrained PDE/sign/domain loophole: exact-integer asymmetric nonlinear PDE solution
    # Discrete 4x4 grid on [0,1]^2 (h = 1/3) with u = 0 on boundary and interior mode u[i,j] in {-1, +1}
    grid = [[Fraction(0) for _ in range(4)] for _ in range(4)]
    grid[1][1] = Fraction(1)
    grid[1][2] = Fraction(-1)
    grid[2][1] = Fraction(1)
    grid[2][2] = Fraction(-1)
    inv_h2 = Fraction(9)
    max_pde_res = Fraction(0)
    for i in (1, 2):
        for j in (1, 2):
            neg_lap = inv_h2 * (
                4 * grid[i][j]
                - grid[i - 1][j]
                - grid[i + 1][j]
                - grid[i][j - 1]
                - grid[i][j + 1]
            )
            res = abs(neg_lap - 36 * (grid[i][j] ** 3))
            if res > max_pde_res:
                max_pde_res = res

    swap_asymmetry = abs(grid[1][2] - grid[2][1])
    print("\n[2] Exact-integer asymmetric solution to -Delta_h u = 36 u^3 on [0,1]^2:")
    print(f"    Exact PDE residual             : {max_pde_res}")
    print(f"    Reflection asymmetry |u12-u21| : {swap_asymmetry}")
    assert max_pde_res == 0
    assert swap_asymmetry == 2
    print("\nAudit confirmed: exact_numeric_verifier cannot verify continuous PDE symmetry and spec omits problem constraints.")


if __name__ == "__main__":
    main()
