import math
from fractions import Fraction


def check_discrete_exact_rational_bypass():
    # Construct a 3D divergence-free shear flow v(x1, x2, x3) = (0, u(x1), 0)
    # on an N=8 periodic grid with an initial discontinuous step profile.
    # Since v only depends on x1 and points along x2, div(v) = 0 identically.
    n = 8
    dx = Fraction(1, n)
    cfl = Fraction(1, 2)
    u0 = [Fraction(1, 1) if i < 4 else Fraction(0, 1) for i in range(n)]

    # One explicit rational Lax-Friedrichs advection step creates numerical
    # dissipation with zero rational conservation residual, mimicking energy
    # dissipation despite having zero Holder regularity (jump discontinuity).
    u1 = [
        Fraction(1 + cfl, 2) * u0[(i - 1) % n] + Fraction(1 - cfl, 2) * u0[(i + 1) % n]
        for i in range(n)
    ]

    mom0 = sum(u0) * dx
    mom1 = sum(u1) * dx
    mom_residual = mom1 - mom0

    e0 = Fraction(1, 2) * sum(val * val for val in u0) * dx
    e1 = Fraction(1, 2) * sum(val * val for val in u1) * dx
    delta_e = e1 - e0

    return {
        "momentum_residual_exact": str(mom_residual),
        "energy_initial": float(e0),
        "energy_after_step": float(e1),
        "energy_drop_exact": str(delta_e),
        "max_jump": float(max(abs(u0[i] - u0[(i - 1) % n]) for i in range(n))),
    }


def check_convex_integration_exactness_obstruction():
    # De Lellis-Szekelyhidi (2014) builds dissipative Euler flows as a uniform
    # limit v = lim_{q -> inf} v_q in C^{0, alpha} (alpha < 1/5, improved to 1/3).
    # Frequency growth lambda_q = ceil(lambda_0^(b^q)) and Reynolds stress error
    # delta_{q+1} = lambda_{q+1}^(-2 * beta) with b = 1.5, beta = 0.19 < 1/5.
    lambda_0 = 2.0
    b = 1.5
    beta = 0.19
    eps_mach = math.ulp(1.0)

    stages = []
    for q in range(0, 11):
        lam_q = math.ceil(lambda_0 ** (b ** q))
        lam_next = math.ceil(lambda_0 ** (b ** (q + 1)))
        reynolds_stress_error = lam_next ** (-2.0 * beta)
        phase_float_error = lam_q * eps_mach
        stages.append((q, lam_q, reynolds_stress_error, phase_float_error))

    return stages


def check_abc_beltrami_float_residual():
    # Smooth steady 3D Euler solution (ABC flow, A=B=C=1):
    # v = (sin(z)+cos(y), sin(x)+cos(z), sin(y)+cos(x)), p = -0.5 * |v|^2.
    # Analytically div(v) = 0 and (v . grad)v + grad(p) = 0 identically.
    # In IEEE-754 float64, evaluating the exact identity yields non-zero residuals,
    # while exact rational arithmetic cannot represent sin/cos at generic nodes.
    x, y, z = 0.7, 1.1, 1.9
    vx = math.sin(z) + math.cos(y)
    vy = math.sin(x) + math.cos(z)
    vz = math.sin(y) + math.cos(x)

    # Analytical derivatives of v and p = -0.5*(vx^2 + vy^2 + vz^2)
    dvx_dx, dvx_dy, dvx_dz = 0.0, -math.sin(y), math.cos(z)
    dvy_dx, dvy_dy, dvy_dz = math.cos(x), 0.0, -math.sin(z)
    dvz_dx, dvz_dy, dvz_dz = -math.sin(x), math.cos(y), 0.0

    div_v = dvx_dx + dvy_dy + dvz_dz
    adv_x = vx * dvx_dx + vy * dvx_dy + vz * dvx_dz
    adv_y = vx * dvy_dx + vy * dvy_dy + vz * dvy_dz
    adv_z = vx * dvz_dx + vy * dvz_dy + vz * dvz_dz

    dp_dx = -(vx * dvx_dx + vy * dvy_dx + vz * dvz_dx)
    dp_dy = -(vx * dvx_dy + vy * dvy_dy + vz * dvz_dy)
    dp_dz = -(vx * dvx_dz + vy * dvy_dz + vz * dvz_dz)

    mom_res = math.sqrt((adv_x + dp_dx) ** 2 + (adv_y + dp_dy) ** 2 + (adv_z + dp_dz) ** 2)
    return {"div_v": div_v, "momentum_residual_l2": mom_res}


def main():
    print("=== FORM-22029 Spec Audit Quantitative Proof ===")
    discrete = check_discrete_exact_rational_bypass()
    print("[1] Exact rational discrete bypass (discontinuous 3D shear, div v = 0):")
    print(f"    Exact rational momentum residual = {discrete['momentum_residual_exact']}")
    print(f"    Energy drop (numerical viscosity) = {discrete['energy_drop_exact']} ({discrete['energy_initial']} -> {discrete['energy_after_step']})")
    print(f"    Spatial jump discontinuity = {discrete['max_jump']} (violates C^(0,alpha) for all alpha > 0)")

    stages = check_convex_integration_exactness_obstruction()
    q5 = stages[5]
    q10 = stages[10]
    print("[2] Convex-integration iterative limit (De Lellis-Szekelyhidi 2014, beta=0.19):")
    print(f"    Stage q={q5[0]}: lambda_q={q5[1]}, Reynolds stress error={q5[2]:.3e} (> 0), float phase error={q5[3]:.3e}")
    print(f"    Stage q={q10[0]}: lambda_q={q10[1]}, Reynolds stress error={q10[2]:.3e} (> 0), float phase error={q10[3]:.3e} (O(1) aliasing!)")

    abc = check_abc_beltrami_float_residual()
    print("[3] Exact smooth ABC Beltrami Euler flow (trivial Delta E = 0):")
    print(f"    Float64 div(v) = {abc['div_v']:.3e}, |(v.grad)v + grad(p)|_2 = {abc['momentum_residual_l2']:.3e} (> 0)")


if __name__ == "__main__":
    main()
