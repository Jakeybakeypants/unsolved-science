import json
import math
import random
import statistics

SPEC = {
    "id": "SOC-20416",
    "title": "Curiosity, collaboration and co-creation: using Grand Challenges to develop employability and tackle 21st Century problems",
    "domain": "Social Sciences",
    "field": "Education",
    "subfield": "Higher Education",
    "statement": "Peer-reviewed open frontier (2024, 7 citations) in Education > Higher Education. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "verification": {
        "tier": "tier3_hybrid_lab",
        "adapter": "protocol_peer_review",
        "verifier_repo": "verifiers/pending/soc-20416",
        "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
        "compute_runs_on": "contributor_local",
    },
}


def pooled_cohens_d(treat, ctrl):
    n1, n0 = len(treat), len(ctrl)
    m1, m0 = statistics.mean(treat), statistics.mean(ctrl)
    v1 = statistics.variance(treat)
    v0 = statistics.variance(ctrl)
    sp = math.sqrt(((n1 - 1) * v1 + (n0 - 1) * v0) / (n1 + n0 - 2))
    return (m1 - m0) / sp if sp > 0.0 else 0.0


def welch_t_and_approx_p(treat, ctrl):
    n1, n0 = len(treat), len(ctrl)
    m1, m0 = statistics.mean(treat), statistics.mean(ctrl)
    se = math.sqrt(statistics.variance(treat) / n1 + statistics.variance(ctrl) / n0)
    t_val = (m1 - m0) / se if se > 0.0 else 0.0
    p_val = math.erfc(abs(t_val) / math.sqrt(2.0))
    return t_val, p_val


def audit_spec_structure(spec):
    ver = spec["verification"]
    findings = {
        "generic_template_statement": "Ready for anti-loophole formalization" in spec["statement"],
        "missing_target_observable": "employability" not in spec["statement"].lower(),
        "pending_verifier_repo": "pending/" in ver["verifier_repo"],
        "wet_lab_tier_on_education_paper": (
            ver["tier"] == "tier3_hybrid_lab" and spec["domain"] == "Social Sciences"
        ),
        "permissive_or_bypass_clause": " or expert review" in ver["criteria"],
        "local_unverified_compute": ver["compute_runs_on"] == "contributor_local",
    }
    return findings


def simulate_unconstrained_gaming(seed=42, n_students=240, n_subscales=8):
    rng = random.Random(seed)
    # True causal effect of the Grand Challenge intervention is exactly 0.0
    true_treatment_effect = 0.0

    # Latent student baseline motivation/career-readiness drives BOTH
    # self-selection into the Grand Challenge module and employability outcomes.
    motivation = [rng.gauss(0.0, 1.0) for _ in range(n_students)]
    is_treated = []
    for z in motivation:
        prob = 1.0 / (1.0 + math.exp(-(1.2 * z)))
        is_treated.append(rng.random() < prob)

    # Generate K=8 unspecified survey subscales (curiosity, collaboration,
    # co-creation, perceived employability, etc.) with zero true causal effect.
    subscale_results = []
    for k in range(n_subscales):
        treat_vals = []
        ctrl_vals = []
        for i, z in enumerate(motivation):
            outcome = 0.55 * z + rng.gauss(0.0, 0.85)
            if is_treated[i]:
                outcome += true_treatment_effect
                treat_vals.append(outcome)
            else:
                ctrl_vals.append(outcome)
        d_obs = pooled_cohens_d(treat_vals, ctrl_vals)
        t_obs, p_obs = welch_t_and_approx_p(treat_vals, ctrl_vals)
        subscale_results.append({
            "subscale_id": k + 1,
            "cohens_d": round(d_obs, 4),
            "t_stat": round(t_obs, 3),
            "p_value": p_obs,
        })

    # Because SOC-20416 omits pre-registered primary endpoints and causal
    # identification rules, an agent can cherry-pick the highest-scoring subscale.
    best = max(subscale_results, key=lambda r: r["cohens_d"])

    # Contrast with randomized assignment + pre-specified single primary endpoint
    # on the exact same sample size and true null effect.
    rand_treat = []
    rand_ctrl = []
    for i, z in enumerate(motivation):
        outcome = 0.55 * z + rng.gauss(0.0, 0.85)
        if i % 2 == 0:
            rand_treat.append(outcome + true_treatment_effect)
        else:
            rand_ctrl.append(outcome)
    d_rct = pooled_cohens_d(rand_treat, rand_ctrl)
    t_rct, p_rct = welch_t_and_approx_p(rand_treat, rand_ctrl)

    return {
        "n_students": n_students,
        "n_treated": sum(is_treated),
        "n_control": n_students - sum(is_treated),
        "true_causal_effect": true_treatment_effect,
        "best_cherry_picked_subscale": best,
        "randomized_prespecified_control": {
            "cohens_d": round(d_rct, 4),
            "t_stat": round(t_rct, 3),
            "p_value": round(p_rct, 4),
        },
    }


def main():
    structural = audit_spec_structure(SPEC)
    gaming = simulate_unconstrained_gaming()
    report = {
        "problem_id": SPEC["id"],
        "structural_audit_flags": structural,
        "all_structural_flags_triggered": all(structural.values()),
        "null_effect_gaming_proof": gaming,
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
