import math
import random
from fractions import Fraction


SPEC = {
    "id": "PHYS-20648",
    "title": "DARPA Grand Challenge",
    "domain": "Physical Sciences",
    "field": "Engineering",
    "subfield": "Transportation Engineering",
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "verifier_repo": "verifiers/pending/phys-20648",
    "criteria": (
        "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification "
        "with zero approximation, submitted via reproducible PR."
    ),
    "statement": (
        "Peer-reviewed open frontier (2007, 14 citations) in Engineering > "
        "Transportation Engineering. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
}


def bicycle_deriv(t, x, y, theta, v=10.0, wheelbase=2.8):
    delta = 0.15 * math.sin(0.5 * t)
    dx = v * math.cos(theta)
    dy = v * math.sin(theta)
    dtheta = (v / wheelbase) * math.tan(delta)
    return dx, dy, dtheta


def integrate_euler(total_t, dt):
    steps = int(round(total_t / dt))
    t, x, y, theta = 0.0, 0.0, 0.0, 0.0
    for _ in range(steps):
        dx, dy, dtheta = bicycle_deriv(t, x, y, theta)
        x += dt * dx
        y += dt * dy
        theta += dt * dtheta
        t += dt
    return x, y, theta


def integrate_rk4(total_t, dt):
    steps = int(round(total_t / dt))
    t, x, y, theta = 0.0, 0.0, 0.0, 0.0
    for _ in range(steps):
        k1 = bicycle_deriv(t, x, y, theta)
        k2 = bicycle_deriv(
            t + 0.5 * dt,
            x + 0.5 * dt * k1[0],
            y + 0.5 * dt * k1[1],
            theta + 0.5 * dt * k1[2],
        )
        k3 = bicycle_deriv(
            t + 0.5 * dt,
            x + 0.5 * dt * k2[0],
            y + 0.5 * dt * k2[1],
            theta + 0.5 * dt * k2[2],
        )
        k4 = bicycle_deriv(
            t + dt,
            x + dt * k3[0],
            y + dt * k3[1],
            theta + dt * k3[2],
        )
        x += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        y += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
        theta += (dt / 6.0) * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2])
        t += dt
    return x, y, theta


def main():
    print("=== PHYS-20648 Spec Audit Reproduction ===")
    print(f"Title: {SPEC['title']} | Subfield: {SPEC['subfield']}")
    print(f"Tier: {SPEC['tier']} | Adapter: {SPEC['adapter']}")
    print(f"Verifier repo status: {SPEC['verifier_repo']} (pending / undefined)")

    total_t = 10.0
    ref_x, ref_y, ref_theta = integrate_rk4(total_t, 0.0005)
    eul_x, eul_y, _ = integrate_euler(total_t, 0.05)
    rk4_x, rk4_y, _ = integrate_rk4(total_t, 0.05)

    euler_err = math.hypot(eul_x - ref_x, eul_y - ref_y)
    rk4_err = math.hypot(rk4_x - ref_x, rk4_y - ref_y)

    rng = random.Random(42)
    sigma_pos = 0.15
    trials = 200
    sq_errors = []
    for _ in range(trials):
        dx = rng.gauss(0.0, sigma_pos)
        dy = rng.gauss(0.0, sigma_pos)
        sq_errors.append(dx * dx + dy * dy)
    sensor_rmse = math.sqrt(sum(sq_errors) / trials)

    # Degenerate trivial solution exploiting missing course, obstacle, and dynamics constraints
    dt_exact = Fraction(1, 20)
    v_exact = Fraction(10, 1)
    steps_exact = 200
    pos_exact = Fraction(0, 1)
    for _ in range(steps_exact):
        pos_exact += v_exact * dt_exact
    target_exact = Fraction(100, 1)
    trivial_residual = abs(pos_exact - target_exact)

    print("\n[1] Realistic Ackermann Ground-Vehicle Simulation vs. Zero-Approximation Rule:")
    print(f"    Euler (dt=0.05s) discretization error: {euler_err:.6e} m (> 0, fails exact check)")
    print(f"    RK4   (dt=0.05s) discretization error: {rk4_err:.6e} m (> 0, fails exact check)")
    print(f"    LiDAR/GPS noise RMSE (sigma=0.15m):    {sensor_rmse:.6f} m (> 0, fails exact check)")

    print("\n[2] Underspecification Gaming Vector (Degenerate 1D Exact Identity):")
    print(f"    Unconstrained rational straight-line residual: {trivial_residual} (exact 0)")
    print(f"    Exact match with zero approximation: {trivial_residual == 0}")

    assert euler_err > 1e-2, "Expected measurable Euler discretization error"
    assert rk4_err > 0.0, "Expected nonzero RK4 discretization/rounding error"
    assert sensor_rmse > 0.1, "Expected realistic sensor localization error"
    assert trivial_residual == 0, "Expected degenerate rational identity to have zero residual"
    print("\nAUDIT CONFIRMED: Tier/adapter mismatch and missing formal problem spec proven.")


if __name__ == "__main__":
    main()
