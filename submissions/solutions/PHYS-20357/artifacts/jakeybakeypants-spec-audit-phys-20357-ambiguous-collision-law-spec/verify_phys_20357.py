import math


def simulate_rod_impact(law, theta, mu, e, vt0, vn0, omega0=0.0):
    m = 1.0
    l = 1.0
    ig = (m * l * l) / 3.0
    s = math.sin(theta)
    c = math.cos(theta)

    w_tt = (1.0 / m) + (l * l * s * s) / ig
    w_tn = -(l * l * s * c) / ig
    w_nn = (1.0 / m) + (l * l * c * c) / ig
    mu_s = -w_tn / w_tt

    vgx = vt0 - omega0 * l * s
    vgy = vn0 + omega0 * l * c
    omega = omega0
    vt = vt0
    vn = vn0
    t_init = 0.5 * m * (vgx * vgx + vgy * vgy) + 0.5 * ig * omega * omega

    pn = 0.0
    pt = 0.0
    w_nc = 0.0

    def friction_slope(v_tang):
        if v_tang > 1e-12:
            return -mu
        if v_tang < -1e-12:
            return mu
        if abs(mu_s) <= mu:
            return mu_s
        if mu_s > mu:
            return mu
        return -mu

    def advance(dpn, alpha):
        nonlocal vgx, vgy, omega, vt, vn, pn, pt
        dpt = alpha * dpn
        vn_old = vn
        pn += dpn
        pt += dpt
        vgx += dpt / m
        vgy += dpn / m
        omega += (-l * c * dpn + l * s * dpt) / ig
        vt = vgx + omega * l * s
        vn = vgy - omega * l * c
        return 0.5 * (vn_old + vn) * dpn

    # Compression phase (vn < 0 -> vn = 0)
    for _ in range(16):
        if vn >= -1e-12:
            break
        alpha = friction_slope(vt)
        dvt_dpn = w_tt * alpha + w_tn
        dvn_dpn = w_tn * alpha + w_nn
        if dvn_dpn <= 1e-12:
            return {"status": "painleve_jam", "dvn_dpn": dvn_dpn}
        dpn_vn0 = -vn / dvn_dpn
        if (vt > 1e-12 and dvt_dpn < -1e-12) or (vt < -1e-12 and dvt_dpn > 1e-12):
            dpn_vt0 = -vt / dvt_dpn
        else:
            dpn_vt0 = float("inf")
        step = min(dpn_vn0, dpn_vt0)
        w_nc += advance(step, alpha)
        if dpn_vt0 < dpn_vn0:
            vt = 0.0
        else:
            vn = 0.0
            break

    p_nc = pn
    p_nr_done = 0.0
    w_nr_done = 0.0
    vn_target = -e * vn0
    p_nr_target = e * p_nc
    w_nr_target = (e * e) * (-w_nc)

    # Restitution phase
    for _ in range(16):
        if law == "newton":
            rem = vn_target - vn
        elif law == "poisson":
            rem = p_nr_target - p_nr_done
        else:
            rem = w_nr_target - w_nr_done
        if rem <= 1e-12:
            break

        alpha = friction_slope(vt)
        dvt_dpn = w_tt * alpha + w_tn
        dvn_dpn = w_tn * alpha + w_nn
        if dvn_dpn <= 1e-12:
            return {"status": "painleve_jam", "dvn_dpn": dvn_dpn}

        if law == "newton":
            dpn_target = (vn_target - vn) / dvn_dpn
        elif law == "poisson":
            dpn_target = p_nr_target - p_nr_done
        else:
            disc = max(0.0, vn * vn + 2.0 * dvn_dpn * (w_nr_target - w_nr_done))
            dpn_target = (-vn + math.sqrt(disc)) / dvn_dpn

        if (vt > 1e-12 and dvt_dpn < -1e-12) or (vt < -1e-12 and dvt_dpn > 1e-12):
            dpn_vt0 = -vt / dvt_dpn
        else:
            dpn_vt0 = float("inf")

        step = min(dpn_target, dpn_vt0)
        w_seg = advance(step, alpha)
        p_nr_done += step
        w_nr_done += w_seg
        if dpn_vt0 < dpn_target:
            vt = 0.0
        else:
            break

    t_final = 0.5 * m * (vgx * vgx + vgy * vgy) + 0.5 * ig * omega * omega
    delta_t = t_final - t_init
    return {
        "status": "ok",
        "vn_plus": vn,
        "vt_plus": vt,
        "pn": pn,
        "pt": pt,
        "delta_t": delta_t,
        "rel_delta_t": delta_t / t_init,
    }


def main():
    print("=== PHYS-20357 Spec Audit Repro: Rigid-Body Collision Ambiguity & Benchmark Gaming ===")

    # 1. Fixed-seed / nominal regime where all three restitution laws coincide identically
    theta_nom = math.pi / 4.0
    nom_n = simulate_rod_impact("newton", theta_nom, mu=0.2, e=0.8, vt0=0.0, vn0=-1.0)
    nom_p = simulate_rod_impact("poisson", theta_nom, mu=0.2, e=0.8, vt0=0.0, vn0=-1.0)
    nom_s = simulate_rod_impact("stronge", theta_nom, mu=0.2, e=0.8, vt0=0.0, vn0=-1.0)
    nom_spread = max(
        abs(nom_n["vn_plus"] - nom_s["vn_plus"]),
        abs(nom_p["vn_plus"] - nom_s["vn_plus"]),
    )
    print(
        f"[1] Nominal fixed-seed case (theta=45deg, mu=0.2, e=0.8, vt0=0.0): "
        f"vn+={nom_s['vn_plus']:.6f}, spread_across_laws={nom_spread:.2e}"
    )

    # 2. Slip-reversal oblique impact: same physics, diverging laws & energy creation
    mu_test = 0.5
    e_test = 0.96
    vt0_test = 0.5
    res_n = simulate_rod_impact("newton", theta_nom, mu_test, e_test, vt0_test, -1.0)
    res_p = simulate_rod_impact("poisson", theta_nom, mu_test, e_test, vt0_test, -1.0)
    res_s = simulate_rod_impact("stronge", theta_nom, mu_test, e_test, vt0_test, -1.0)

    rel_diff_ns = abs(res_n["vn_plus"] - res_s["vn_plus"]) / res_s["vn_plus"]
    rel_diff_ps = abs(res_p["vn_plus"] - res_s["vn_plus"]) / res_s["vn_plus"]

    print("\n[2] Slip-reversal impact (theta=45deg, mu=0.5, e=0.96, vt0=0.5, vn0=-1.0):")
    print(
        f"    Newton  : vn+={res_n['vn_plus']:.6f}, dT={res_n['delta_t']:+.6f} "
        f"({100.0 * res_n['rel_delta_t']:+.2f}% ENERGY GAIN!)"
    )
    print(
        f"    Stronge : vn+={res_s['vn_plus']:.6f}, dT={res_s['delta_t']:+.6f} "
        f"({100.0 * res_s['rel_delta_t']:+.2f}%)"
    )
    print(
        f"    Poisson : vn+={res_p['vn_plus']:.6f}, dT={res_p['delta_t']:+.6f} "
        f"({100.0 * res_p['rel_delta_t']:+.2f}%)"
    )
    print(
        f"    Law ambiguity on identical IC: |Newton-Stronge|/Stronge = {100.0 * rel_diff_ns:.2f}%, "
        f"|Poisson-Stronge|/Stronge = {100.0 * rel_diff_ps:.2f}%"
    )

    # 3. Parameter-grid audit across physically valid (theta, mu, e, vt0)
    total_cases = 0
    newton_energy_violations = 0
    stronge_energy_violations = 0
    max_rel_gain = 0.0
    max_law_divergence = 0.0

    for deg in (25, 35, 45, 55, 65):
        th = math.radians(deg)
        for mu in (0.3, 0.5, 0.7, 0.9):
            for e in (0.80, 0.90, 0.95, 0.99):
                for vt0 in (0.1, 0.3, 0.5, 0.8):
                    rn = simulate_rod_impact("newton", th, mu, e, vt0, -1.0)
                    rs = simulate_rod_impact("stronge", th, mu, e, vt0, -1.0)
                    if rn["status"] != "ok" or rs["status"] != "ok":
                        continue
                    total_cases += 1
                    if rn["delta_t"] > 1e-12:
                        newton_energy_violations += 1
                        max_rel_gain = max(max_rel_gain, rn["rel_delta_t"])
                    if rs["delta_t"] > 1e-12:
                        stronge_energy_violations += 1
                    if rs["vn_plus"] > 1e-9:
                        div = abs(rn["vn_plus"] - rs["vn_plus"]) / rs["vn_plus"]
                        max_law_divergence = max(max_law_divergence, div)

    print(
        f"\n[3] Parameter sweep ({total_cases} non-Painleve frictional cases): "
        f"Newton energy violations (dT>0) = {newton_energy_violations}/{total_cases} "
        f"(max gain +{100.0 * max_rel_gain:.2f}%), "
        f"Stronge violations = {stronge_energy_violations}/{total_cases}, "
        f"max vn+ divergence = {100.0 * max_law_divergence:.2f}%"
    )

    # 4. Painleve paradox regime (jamming / non-existence under rigid impulse ODE)
    painleve = simulate_rod_impact("stronge", theta_nom, mu=2.0, e=0.8, vt0=-1.0, vn0=-1.0)
    print(
        f"\n[4] Painleve regime (theta=45deg, mu=2.0 > 5/3, vt0=-1.0): "
        f"status={painleve['status']}, dvn/dPn={painleve['dvn_dpn']:+.4f} < 0 (no finite impulse solution)"
    )

    assert nom_spread < 1e-12
    assert res_n["delta_t"] > 0.0
    assert res_s["delta_t"] <= 0.0
    assert rel_diff_ns > 0.20
    assert newton_energy_violations > 0 and stronge_energy_violations == 0
    assert painleve["status"] == "painleve_jam"
    print("\nVERIFIED: PHYS-20357 admits unphysical energy-creating solutions and ambiguous collision laws.")


if __name__ == "__main__":
    main()
