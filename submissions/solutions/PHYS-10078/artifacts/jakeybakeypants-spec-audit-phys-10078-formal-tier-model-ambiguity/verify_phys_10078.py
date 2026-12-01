import math


def hlm_discriminant_and_roots(n, eps=1.0):
    a = (n + 8.0) / 6.0
    b = -(1.0 + 36.0 / n)
    c = 648.0 / (n * n)
    disc = b * b - 4.0 * a * c
    if disc < 0.0:
        return disc, None
    sqrt_disc = math.sqrt(disc)
    u_minus = eps * (-b - sqrt_disc) / (2.0 * a)
    u_plus = eps * (-b + sqrt_disc) / (2.0 * a)
    return disc, (u_minus, u_plus)


def rk4_hlm_flow(u0, f0, eps=1.0, n=2, dl=0.005, steps=2000):
    u, f = u0, f0

    def betas(u_val, f_val):
        du = eps * u_val - ((n + 8.0) / 6.0) * (u_val * u_val) + 3.0 * f_val * u_val - 4.5 * (f_val * f_val)
        df = eps * f_val - (n / 12.0) * (f_val * f_val)
        return du, df

    for step in range(1, steps + 1):
        k1u, k1f = betas(u, f)
        k2u, k2f = betas(u + 0.5 * dl * k1u, f + 0.5 * dl * k1f)
        k3u, k3f = betas(u + 0.5 * dl * k2u, f + 0.5 * dl * k2f)
        k4u, k4f = betas(u + dl * k3u, f + dl * k3f)
        u += (dl / 6.0) * (k1u + 2.0 * k2u + 2.0 * k3u + k4u)
        f += (dl / 6.0) * (k1f + 2.0 * k2f + 2.0 * k3f + k4f)
        if u < 0.0:
            return False, step * dl, u, f
    return True, steps * dl, u, f


def main():
    n_crit = 180.0 + 24.0 * math.sqrt(60.0)
    eps = 1.0

    print("PHYS-10078 Spec Audit: Model & Verification Tier Ambiguity")
    print(f"HLM 1-loop (d = 4 - eps) critical real-component threshold n_c = {n_crit:.6f}")

    disc_phys, roots_phys = hlm_discriminant_and_roots(n=2, eps=eps)
    print(f"1) Gauge/director-coupled HLM (n=2 physical N-SmA): disc = {disc_phys:.4f}, fixed_points = {roots_phys}")
    stable_hlm, l_cross, u_end_hlm, f_end_hlm = rk4_hlm_flow(u0=0.5, f0=0.2, eps=eps, n=2)
    print(f"   RG flow from (u0=0.5, f0=0.2): stable_positive={stable_hlm}, u<0 runaway at l={l_cross:.3f} (u={u_end_hlm:.4f}, f={f_end_hlm:.4f})")

    stable_xy, l_xy, u_end_xy, _ = rk4_hlm_flow(u0=0.5, f0=0.0, eps=eps, n=2)
    u_wf = 6.0 * eps / (2.0 + 8.0)
    print(f"2) Uncoupled O(2) XY limit (f0=0.0): stable_positive={stable_xy} at l={l_xy:.3f}, u_end={u_end_xy:.6f}, exact u*_WF={u_wf:.6f}")

    disc_366, roots_366 = hlm_discriminant_and_roots(n=366, eps=eps)
    print(f"3) Large-n HLM (n=366 > n_c): disc = {disc_366:.8f}, fixed_points = ({roots_366[0]:.6f}, {roots_366[1]:.6f})")

    assert disc_phys < 0.0 and roots_phys is None
    assert not stable_hlm and u_end_hlm < 0.0
    assert stable_xy and abs(u_end_xy - u_wf) < 1e-4
    assert disc_366 > 0.0 and roots_366 is not None
    print("VERIFIED: Ambiguous model formulation yields opposite exact answers (runaway first-order vs continuous XY) under tier1_formal.")


if __name__ == "__main__":
    main()
