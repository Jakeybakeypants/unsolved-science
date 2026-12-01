#!/usr/bin/env python3
"""Quantitative spec-audit repro for PHYS-20222 (Open Problems Concerning Michell Trusses)."""

import math


def build_equilibrium_matrix(nodes, free_indices, bars):
    """Build equilibrium matrix B (2*n_free x n_bars) so B @ q = f_ext."""
    n_free = len(free_indices)
    free_map = {idx: pos for pos, idx in enumerate(free_indices)}
    n_bars = len(bars)
    b_mat = [[0.0 for _ in range(n_bars)] for _ in range(2 * n_free)]
    lengths = []
    for col, (i, j) in enumerate(bars):
        xi, yi = nodes[i]
        xj, yj = nodes[j]
        dx = xj - xi
        dy = yj - yi
        length = math.hypot(dx, dy)
        lengths.append(length)
        ux = dx / length
        uy = dy / length
        if i in free_map:
            row = 2 * free_map[i]
            b_mat[row][col] -= ux
            b_mat[row + 1][col] -= uy
        if j in free_map:
            row = 2 * free_map[j]
            b_mat[row][col] += ux
            b_mat[row + 1][col] += uy
    return b_mat, lengths


def mat_vec(mat, vec):
    return [sum(row[j] * vec[j] for j in range(len(vec))) for row in mat]


def stiffness_matrix(b_mat, lengths, forces, youngs_modulus=1000.0, sigma_0=1.0):
    """Assemble tangent stiffness K = B @ diag(k_e) @ B^T with k_e = E * A_e / l_e."""
    n_dof = len(b_mat)
    n_bars = len(lengths)
    k_e = [youngs_modulus * (abs(forces[c]) / sigma_0) / lengths[c] for c in range(n_bars)]
    k_mat = [[0.0 for _ in range(n_dof)] for _ in range(n_dof)]
    for r in range(n_dof):
        for s in range(r, n_dof):
            val = sum(b_mat[r][c] * k_e[c] * b_mat[s][c] for c in range(n_bars))
            k_mat[r][s] = val
            k_mat[s][r] = val
    return k_mat


def matrix_rank_and_det(mat, tol=1e-10):
    """Compute numerical rank and determinant via Gaussian elimination with partial pivoting."""
    n = len(mat)
    a = [row[:] for row in mat]
    det = 1.0
    row_idx = 0
    for col in range(n):
        if row_idx >= n:
            break
        pivot_row = max(range(row_idx, n), key=lambda r: abs(a[r][col]))
        if abs(a[pivot_row][col]) <= tol:
            det = 0.0
            continue
        if pivot_row != row_idx:
            a[row_idx], a[pivot_row] = a[pivot_row], a[row_idx]
            det = -det
        piv = a[row_idx][col]
        det *= piv
        for r in range(row_idx + 1, n):
            factor = a[r][col] / piv
            for c in range(col, n):
                a[r][c] -= factor * a[row_idx][c]
        row_idx += 1
    if row_idx < n:
        det = 0.0
    return row_idx, det


def build_two_bar_baseline(length_L, half_height_H=1.0, load_P=1.0):
    nodes = [(0.0, half_height_H), (0.0, -half_height_H), (length_L, 0.0)]
    free_indices = [2]
    bars = [(0, 2), (1, 2)]
    l_bar = math.hypot(length_L, half_height_H)
    f_mag = load_P * l_bar / (2.0 * half_height_H)
    forces = [f_mag, -f_mag]
    f_ext = [0.0, -load_P]
    return nodes, free_indices, bars, forces, f_ext


def build_kbay_truss(num_bays, load_P=1.0):
    """Explicit K-bay 45-degree X-braced cantilever truss of span L = 2*K, half-height H = 1."""
    nodes = [(0.0, 1.0), (0.0, -1.0)]
    bars = []
    forces = []
    prev_top = 0
    prev_bot = 1
    diag_f = load_P * math.sqrt(2.0) / 2.0
    for b in range(1, num_bays):
        x = 2.0 * b
        top_idx = len(nodes)
        nodes.append((x, 1.0))
        bot_idx = len(nodes)
        nodes.append((x, -1.0))
        f_chord = load_P * ((num_bays - b) + 0.5)
        bars.extend([(prev_top, top_idx), (prev_bot, bot_idx), (prev_bot, top_idx), (prev_top, bot_idx)])
        forces.extend([f_chord, -f_chord, -diag_f, diag_f])
        prev_top = top_idx
        prev_bot = bot_idx
    tip_idx = len(nodes)
    nodes.append((2.0 * num_bays, 0.0))
    f_tip = load_P * math.sqrt(5.0) / 2.0
    bars.extend([(prev_top, tip_idx), (prev_bot, tip_idx)])
    forces.extend([f_tip, -f_tip])
    free_indices = list(range(2, len(nodes)))
    f_ext = [0.0 for _ in range(2 * len(free_indices))]
    f_ext[-1] = -load_P
    return nodes, free_indices, bars, forces, f_ext


def compute_volume(lengths, forces, sigma_0=1.0):
    return sum(lengths[c] * abs(forces[c]) / sigma_0 for c in range(len(lengths)))


def main():
    print("=== PHYS-20222 Spec Audit: Michell Truss Benchmark Loopholes ===\n")

    # 1. Mesh-refinement / coarse-baseline gaming without solving any open problem
    print("[1] Coarse-baseline gaming via textbook K-bay triangulation (H=1, P=1, sigma_0=1):")
    for k in (2, 3, 5, 10):
        span_L = 2.0 * k
        b_nodes, b_free, b_bars, b_forces, b_fext = build_two_bar_baseline(span_L)
        b_mat_base, b_len = build_equilibrium_matrix(b_nodes, b_free, b_bars)
        res_base = max(abs(x - y) for x, y in zip(mat_vec(b_mat_base, b_forces), b_fext))
        vol_base = compute_volume(b_len, b_forces)

        k_nodes, k_free, k_bars, k_forces, k_fext = build_kbay_truss(k)
        b_mat_k, k_len = build_equilibrium_matrix(k_nodes, k_free, k_bars)
        res_k = max(abs(x - y) for x, y in zip(mat_vec(b_mat_k, k_forces), k_fext))
        vol_k = compute_volume(k_len, k_forces)
        assert res_base < 1e-12 and res_k < 1e-12
        pct = 100.0 * (vol_base - vol_k) / vol_base
        print(f"  L={span_L:4.1f} (K={k:2d} bays): 2-bar={vol_base:6.2f}, K-bay={vol_k:6.2f} "
              f"(-{pct:5.2f}%, max_eq_err={res_k:.2e})")

    # Verify stability of 3-bay truss
    k3_nodes, k3_free, k3_bars, k3_forces, _ = build_kbay_truss(3)
    b_mat_3, len_3 = build_equilibrium_matrix(k3_nodes, k3_free, k3_bars)
    k_mat_3 = stiffness_matrix(b_mat_3, len_3, k3_forces)
    rank_3, det_3 = matrix_rank_and_det(k_mat_3)
    assert rank_3 == 2 * len(k3_free)

    # 2. Fixed-seed overfitting to a singular kinematic mechanism
    print("\n[2] Fixed-seed overfitting to a singular kinematic mechanism (L=6, H=1):")
    m_nodes = [(0.0, 1.0), (0.0, -1.0), (3.0, 0.5), (6.0, 0.0)]
    m_free = [2, 3]
    m_bars = [(0, 2), (2, 3), (1, 3)]
    f_val = math.sqrt(37.0) / 2.0
    m_forces = [f_val, f_val, -f_val]
    m_fext = [0.0, 0.0, 0.0, -1.0]
    b_mat_m, len_m = build_equilibrium_matrix(m_nodes, m_free, m_bars)
    res_m = max(abs(x - y) for x, y in zip(mat_vec(b_mat_m, m_forces), m_fext))
    k_mat_m = stiffness_matrix(b_mat_m, len_m, m_forces)
    rank_m, det_m = matrix_rank_and_det(k_mat_m)
    # Exact zero-energy mechanism mode v_mech = (1, 6, 0, 0) orthogonal to im(B)
    v_mech = [1.0, 6.0, 0.0, 0.0]
    v_norm = math.sqrt(sum(x * x for x in v_mech))
    v_unit = [x / v_norm for x in v_mech]
    bt_v = [sum(b_mat_m[r][c] * v_unit[r] for r in range(len(v_unit))) for c in range(len(m_bars))]
    max_bt_v = max(abs(val) for val in bt_v)
    eps_pert = 1e-6
    assert res_m < 1e-12 and rank_m == 3 and abs(det_m) < 1e-12 and max_bt_v < 1e-14
    print(f"  3-bay truss: DOFs={2*len(k3_free)}, rank(K)={rank_3}, det(K)={det_3:.3e} (stable)")
    print(f"  Mechanism:   DOFs={2*len(m_free)}, rank(K)={rank_m}, det(K)={det_m:.3e} (SINGULAR!)")
    print(f"  Passes fixed-seed equilibrium (residual={res_m:.2e}), ||B^T v_mech||_inf={max_bt_v:.2e}")
    print(f"  Minimum un-equilibratable residual under {eps_pert:.0e} transverse perturbation: {eps_pert:.2e}")

    # 3. Equilibrium-tolerance accumulation & Euler buckling domain mismatch
    print("\n[3] Equilibrium-tolerance leakage & Euler buckling failure (L=6, H=1):")
    n_seg = 50
    dx = 6.0 / n_seg
    for eps_tol in (1e-3, 1e-2):
        # Top and bottom chord each leak +eps_tol downward at n_seg nodes => 2*eps_tol shear leak per station
        shear_leak = n_seg * 2.0 * eps_tol
        vol_leak = sum(
            sum(2.0 * eps_tol * ((i - k) * dx) for i in range(k + 1, n_seg + 1)) * dx / 1.0
            for k in range(n_seg)
        )
        print(f"  N={n_seg} chord nodes, tol={eps_tol:.0e}: leaked_shear={shear_leak:.3f} "
              f"({100.0*shear_leak:.1f}% of P), fake_vol_drop={vol_leak:.3f} "
              f"({100.0*vol_leak/29.0:.1f}% of V_3bay)")

    # Euler buckling check in structural steel (E/sigma_0 = 800, dimensionless P = 1e-3)
    p_dim = 1e-3
    e_mod = 800.0
    sigma_0 = 1.0
    # 2-bar compression member: |F| = (sqrt(37)/2)*P, length = sqrt(37)
    f_comp_2bar = p_dim * math.sqrt(37.0) / 2.0
    l_comp_2bar = math.sqrt(37.0)
    a_pl_2bar = f_comp_2bar / sigma_0
    p_cr_2bar = math.pi * e_mod * (a_pl_2bar ** 2) / (4.0 * (l_comp_2bar ** 2))
    # 3-bay bay-1 bottom compression chord: |F| = 2.5*P, length = 2.0
    f_comp_3bay = 2.5 * p_dim
    l_comp_3bay = 2.0
    a_pl_3bay = f_comp_3bay / sigma_0
    p_cr_3bay = math.pi * e_mod * (a_pl_3bay ** 2) / (4.0 * (l_comp_3bay ** 2))
    print(f"  Steel buckling check (E/sigma_0=800, P=1e-3):")
    print(f"    2-bar compression bar:   |F|={f_comp_2bar:.3e}, P_Euler={p_cr_2bar:.3e} "
          f"(overload={f_comp_2bar/p_cr_2bar:.2f}x -> FAILS)")
    print(f"    3-bay bay-1 chord:       |F|={f_comp_3bay:.3e}, P_Euler={p_cr_3bay:.3e} "
          f"(overload={f_comp_3bay/p_cr_3bay:.2f}x -> FAILS)")


if __name__ == "__main__":
    main()
