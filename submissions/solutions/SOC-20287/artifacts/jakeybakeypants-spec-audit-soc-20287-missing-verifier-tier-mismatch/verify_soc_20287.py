import json
import math
import random

SPEC = {
    "id": "SOC-20287",
    "title": "Race and Ethnicity in the Social Work Grand Challenges",
    "domain": "Social Sciences",
    "field": "Sociology",
    "subfield": "Race & Ethnicity",
    "statement": (
        "Peer-reviewed open frontier (2021, 26 citations) in Sociology > "
        "Race & Ethnicity. Ready for anti-loophole formalization, benchmarking, "
        "or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier3_hybrid_lab",
        "adapter": "protocol_peer_review",
        "verifier_repo": "verifiers/pending/soc-20287",
        "criteria": (
            "Two-stage validation: reproducible in-silico / analytical screening "
            "followed by experimental lab confirmation or expert review."
        ),
    },
}


def audit_spec_structure(spec):
    issues = []
    ver = spec["verification"]
    if ver["verifier_repo"].startswith("verifiers/pending/"):
        issues.append("pending_verifier_repo")
    if "Ready for anti-loophole formalization" in spec["statement"]:
        issues.append("unformalized_placeholder_statement")
    if spec["domain"] == "Social Sciences" and ver["tier"] == "tier3_hybrid_lab":
        issues.append("tier_domain_mismatch_hybrid_lab_for_sociology")
    if "or expert review" in ver["criteria"]:
        issues.append("disjunctive_review_fallback_no_quantitative_gate")
    return issues


def simpsons_paradox_demonstration():
    # Exact counts across two need strata (0 = low baseline need, 1 = high baseline need)
    # Group A has higher outcome rate marginally (+12.0 pp) yet lower rate in every stratum (-10.0 pp).
    strata = [
        {"name": "stratum_0_low_need", "a_pos": 400, "a_n": 500, "b_pos": 90, "b_n": 100},
        {"name": "stratum_1_high_need", "a_pos": 50, "a_n": 100, "b_pos": 540, "b_n": 900},
    ]
    stratum_diffs = []
    a_total_pos = 0
    a_total_n = 0
    b_total_pos = 0
    b_total_n = 0
    for s in strata:
        pa = s["a_pos"] / s["a_n"]
        pb = s["b_pos"] / s["b_n"]
        stratum_diffs.append((s["name"], pa, pb, pa - pb))
        a_total_pos += s["a_pos"]
        a_total_n += s["a_n"]
        b_total_pos += s["b_pos"]
        b_total_n += s["b_n"]
    marginal_pa = a_total_pos / a_total_n
    marginal_pb = b_total_pos / b_total_n
    marginal_diff = marginal_pa - marginal_pb
    return stratum_diffs, marginal_pa, marginal_pb, marginal_diff


def subgroup_phacking_fwer(trials=300, k_subgroups=20, n_per_arm=100, seed=42):
    rng = random.Random(seed)
    false_positive_trials = 0
    max_abs_z_values = []
    for _ in range(trials):
        trial_hit = False
        max_z = 0.0
        for _ in range(k_subgroups):
            c1 = sum(1 for _ in range(n_per_arm) if rng.random() < 0.5)
            c2 = sum(1 for _ in range(n_per_arm) if rng.random() < 0.5)
            p1 = c1 / n_per_arm
            p2 = c2 / n_per_arm
            p_pool = (c1 + c2) / (2 * n_per_arm)
            se = math.sqrt(2.0 * p_pool * (1.0 - p_pool) / n_per_arm)
            z = abs((p1 - p2) / se) if se > 0.0 else 0.0
            if z > max_z:
                max_z = z
            if z >= 1.95996:
                trial_hit = True
        if trial_hit:
            false_positive_trials += 1
        max_abs_z_values.append(max_z)
    empirical_fwer = false_positive_trials / trials
    theoretical_fwer = 1.0 - (0.95 ** k_subgroups)
    mean_max_z = sum(max_abs_z_values) / len(max_abs_z_values)
    return empirical_fwer, theoretical_fwer, mean_max_z


def main():
    issues = audit_spec_structure(SPEC)
    stratum_diffs, m_pa, m_pb, m_diff = simpsons_paradox_demonstration()
    emp_fwer, theo_fwer, mean_max_z = subgroup_phacking_fwer()

    assert len(issues) == 4, f"Expected 4 structural issues, found {issues}"
    assert m_diff > 0.10 and all(d[3] < -0.09 for d in stratum_diffs)
    assert emp_fwer > 0.55

    report = {
        "problem_id": SPEC["id"],
        "structural_issues": issues,
        "simpsons_paradox_estimand_flip": {
            "marginal_gap_a_minus_b": round(m_diff, 4),
            "marginal_rate_a": round(m_pa, 4),
            "marginal_rate_b": round(m_pb, 4),
            "within_stratum_gaps": {
                name: round(diff, 4) for name, _, _, diff in stratum_diffs
            },
            "reversal_magnitude_pp": round((m_diff - stratum_diffs[0][3]) * 100.0, 2),
        },
        "null_subgroup_phacking_k20": {
            "trials": 300,
            "k_subgroups": 20,
            "n_per_arm": 100,
            "empirical_fwer_at_p05": round(emp_fwer, 4),
            "theoretical_fwer_at_p05": round(theo_fwer, 4),
            "mean_max_abs_z_under_null": round(mean_max_z, 4),
        },
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
