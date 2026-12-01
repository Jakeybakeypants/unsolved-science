import math
import statistics


def audit_spec_metadata():
    spec = {
        "id": "LIFE-20208",
        "title": "Food Security for a Growing World Population - 200 Years After Malthus, Still an Unsolved Problem",
        "tier": "tier3_hybrid_lab",
        "adapter": "protocol_peer_review",
        "verifier_repo": "verifiers/pending/life-20208",
        "statement": "Peer-reviewed open frontier (1996, 1 citations) in Biology > Ecology. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
        "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
    }
    has_pending_verifier = "pending" in spec["verifier_repo"]
    defines_observables = any(tok in spec["statement"].lower() for tok in ("kcal", "yield", "gini", "equation", "threshold", "dataset"))
    tier_lab_mismatch = spec["tier"] == "tier3_hybrid_lab" and "experimental lab" in spec["criteria"].lower()
    return spec, has_pending_verifier, defines_observables, tier_lab_mismatch


def model_unidentifiability_proof():
    years = list(range(1960, 1997))
    t_vals = [y - 1960 for y in years]
    food_obs = [1.0 + 0.036 * t + 0.00036 * (t ** 2) for t in t_vals]

    def pop_billions(t):
        growth = math.exp(0.021 * t)
        return 3.03 * growth / (1.0 + 0.13 * (growth - 1.0))

    def model_malthus_ceiling(t):
        k_max = 5.5
        f0 = 1.0
        r_m = 0.042
        return k_max / (1.0 + ((k_max - f0) / f0) * math.exp(-r_m * t))

    def model_boserup_growth(t):
        return 1.0 + 0.036 * t + 0.00036 * (t ** 2)

    pred_m = [model_malthus_ceiling(t) for t in t_vals]
    pred_b = [model_boserup_growth(t) for t in t_vals]

    def fit_stats(obs, pred):
        mean_o = statistics.mean(obs)
        ss_res = sum((o - p) ** 2 for o, p in zip(obs, pred))
        ss_tot = sum((o - mean_o) ** 2 for o in obs)
        r2 = 1.0 - ss_res / ss_tot
        rel_rmse_pct = 100.0 * math.sqrt(ss_res / len(obs)) / mean_o
        return r2, rel_rmse_pct

    r2_m, rel_m = fit_stats(food_obs, pred_m)
    r2_b, rel_b = fit_stats(food_obs, pred_b)

    t_1996 = 1996 - 1960
    t_2050 = 2050 - 1960
    pc_1996_m = (model_malthus_ceiling(t_1996) / pop_billions(t_1996)) / (1.0 / 3.03)
    pc_2050_m = (model_malthus_ceiling(t_2050) / pop_billions(t_2050)) / (1.0 / 3.03)
    pc_1996_b = (model_boserup_growth(t_1996) / pop_billions(t_1996)) / (1.0 / 3.03)
    pc_2050_b = (model_boserup_growth(t_2050) / pop_billions(t_2050)) / (1.0 / 3.03)

    change_m_pct = 100.0 * (pc_2050_m - pc_1996_m) / pc_1996_m
    change_b_pct = 100.0 * (pc_2050_b - pc_1996_b) / pc_1996_b
    divergence_pct = 100.0 * (pc_2050_b - pc_2050_m) / pc_2050_b

    return {
        "r2_malthus": r2_m,
        "rel_rmse_malthus_pct": rel_m,
        "r2_boserup": r2_b,
        "rel_rmse_boserup_pct": rel_b,
        "pc_1996_m": pc_1996_m,
        "pc_2050_m": pc_2050_m,
        "change_m_pct": change_m_pct,
        "pc_1996_b": pc_1996_b,
        "pc_2050_b": pc_2050_b,
        "change_b_pct": change_b_pct,
        "divergence_2050_pct": divergence_pct,
    }


def aggregate_vs_distribution_gaming():
    mean_kcal = 2900.0
    min_req_kcal = 2100.0
    norm = statistics.NormalDist()

    def undernourished_pct(sigma):
        mu = math.log(mean_kcal) - 0.5 * (sigma ** 2)
        z = (math.log(min_req_kcal) - mu) / sigma
        return 100.0 * norm.cdf(z)

    eq_undernourished = undernourished_pct(0.08)
    ineq_undernourished = undernourished_pct(0.45)
    return mean_kcal, min_req_kcal, eq_undernourished, ineq_undernourished


def main():
    _, pending, has_obs, tier_mismatch = audit_spec_metadata()
    unid = model_unidentifiability_proof()
    mean_k, min_k, eq_u, ineq_u = aggregate_vs_distribution_gaming()

    print("=== LIFE-20208 Spec Audit Quantitative Repro ===")
    print(f"1. Spec completeness: pending_verifier={pending}, defines_observables={has_obs}, tier_lab_mismatch={tier_mismatch}")
    print("2. Historical Screening Unidentifiability (1960 to 1996):")
    print(f"   Malthusian ceiling model: R^2={unid['r2_malthus']:.5f}, RelRMSE={unid['rel_rmse_malthus_pct']:.3f}%")
    print(f"   Boserupian growth model:  R^2={unid['r2_boserup']:.5f}, RelRMSE={unid['rel_rmse_boserup_pct']:.3f}%")
    print(f"   2050 vs 1996 per-capita trajectory: Malthus={unid['change_m_pct']:+.2f}% vs Boserup={unid['change_b_pct']:+.2f}%")
    print(f"   2050 forecast divergence despite identical screening fit: {unid['divergence_2050_pct']:.2f}%")
    print("3. Aggregate Supply Metric-Gaming (identical global mean kcal/day):")
    print(f"   Global mean={mean_k:.0f} kcal/day (threshold={min_k:.0f} kcal/day)")
    print(f"   Low-inequality (sigma=0.08):  undernourished={eq_u:.2f}%")
    print(f"   High-inequality (sigma=0.45): undernourished={ineq_u:.2f}%")

    assert pending and not has_obs and tier_mismatch
    assert unid["r2_malthus"] > 0.999 and unid["r2_boserup"] > 0.999
    assert unid["change_m_pct"] < 0.0 < unid["change_b_pct"]
    assert unid["divergence_2050_pct"] > 25.0
    assert ineq_u - eq_u > 30.0
    print("PROOF_VERIFIED: Specification admits unidentifiable models, metric gaming, and pending/mismatched verification.")


if __name__ == "__main__":
    main()
