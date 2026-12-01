import json
import math

SPEC = {
    "id": "BIO-10086",
    "title": "Blue whale. There is not much data on the sexuality of the blue whale.",
    "domain": "Life Sciences",
    "field": "Biology",
    "subfield": "Microbiology",
    "scinet_subfield_id": "biology__microbiology",
    "status": "open",
    "spec_audit": "community_audit_needed",
    "source_type": "wikipedia_unsolved",
    "statement": "Blue whale. There is not much data on the sexuality of the blue whale.",
    "verification": {
        "tier": "tier3_hybrid_lab",
        "adapter": "protocol_peer_review",
        "verifier_repo": "verifiers/pending/bio-10086",
        "criteria": "Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.",
        "compute_runs_on": "contributor_local",
    },
    "sources": [
        {
            "label": "Wikipedia - List of unsolved problems in biology",
            "url": "https://en.wikipedia.org/wiki/List_of_unsolved_problems_in_biology#Ethology",
        }
    ],
    "impact_rank": "nobel",
}


def audit_structural_defects(spec: dict) -> dict:
    statement = spec["statement"]
    title = spec["title"]
    source_url = spec["sources"][0]["url"]
    verifier_repo = spec["verification"]["verifier_repo"]
    criteria = spec["verification"]["criteria"]

    whale_length_m = 27.0
    microbe_length_m = 2.0e-6
    whale_mass_kg = 1.2e5
    microbe_mass_kg = 1.0e-15

    return {
        "statement_equals_title": statement == title,
        "statement_word_count": len(statement.split()),
        "statement_char_count": len(statement),
        "subfield_declared": spec["subfield"],
        "scinet_subfield_id": spec["scinet_subfield_id"],
        "source_anchor": source_url.split("#")[-1] if "#" in source_url else "none",
        "taxonomy_mismatch": spec["subfield"] == "Microbiology" and "#Ethology" in source_url,
        "length_scale_mismatch_orders": round(math.log10(whale_length_m / microbe_length_m), 2),
        "mass_scale_mismatch_orders": round(math.log10(whale_mass_kg / microbe_mass_kg), 2),
        "verifier_is_pending": "pending/" in verifier_repo,
        "has_expert_review_disjunction": "or expert review" in criteria.lower(),
    }


def audit_sample_size_ambiguity() -> dict:
    z_95 = 1.959963984540054
    z_80 = 0.8416212335729143

    ci_requirements = {}
    for eps in (0.20, 0.10, 0.05, 0.01):
        n_req = math.ceil((z_95 ** 2) * 0.25 / (eps ** 2))
        ci_requirements[f"half_width_{eps:.2f}"] = n_req

    power_requirements = {}
    p1 = 0.50
    for delta in (0.30, 0.20, 0.10, 0.05):
        p2 = p1 + delta
        p_bar = 0.5 * (p1 + p2)
        num = (
            z_95 * math.sqrt(2.0 * p_bar * (1.0 - p_bar))
            + z_80 * math.sqrt(p1 * (1.0 - p1) + p2 * (1.0 - p2))
        ) ** 2
        power_requirements[f"delta_{delta:.2f}"] = math.ceil(num / (delta ** 2))

    ci_vals = list(ci_requirements.values())
    pwr_vals = list(power_requirements.values())
    return {
        "ci_sample_sizes": ci_requirements,
        "ci_ambiguous_ratio": round(max(ci_vals) / min(ci_vals), 2),
        "two_group_power80_per_arm": power_requirements,
        "power_ambiguous_ratio": round(max(pwr_vals) / min(pwr_vals), 2),
    }


def audit_nonidentifiability(n_obs: int = 200, k_events: int = 24) -> dict:
    hypotheses = [
        {"label": "rare_monogamous_high_visibility", "theta": 0.15, "delta": 0.80},
        {"label": "moderate_prevalence_partial_visibility", "theta": 0.30, "delta": 0.40},
        {"label": "high_promiscuity_low_pelagic_detection", "theta": 0.80, "delta": 0.15},
    ]

    results = []
    logliks = []
    max_abs_det = 0.0
    for h in hypotheses:
        theta = h["theta"]
        delta = h["delta"]
        q = theta * delta
        ll = k_events * math.log(q) + (n_obs - k_events) * math.log(1.0 - q)
        scale = n_obs / (q * (1.0 - q))
        i_tt = scale * (delta ** 2)
        i_td = scale * (theta * delta)
        i_dd = scale * (theta ** 2)
        det_fim = i_tt * i_dd - i_td * i_td
        max_abs_det = max(max_abs_det, abs(det_fim))
        logliks.append(ll)
        results.append({
            "hypothesis": h["label"],
            "theta_true_prevalence": theta,
            "delta_detection_prob": delta,
            "effective_q": round(q, 6),
            "log_likelihood": round(ll, 8),
            "fisher_det": det_fim,
        })

    return {
        "n_obs": n_obs,
        "k_events": k_events,
        "models": results,
        "max_loglik_spread": max(logliks) - min(logliks),
        "max_abs_fisher_determinant": max_abs_det,
    }


def main() -> None:
    structural = audit_structural_defects(SPEC)
    sample_ambiguity = audit_sample_size_ambiguity()
    identifiability = audit_nonidentifiability()

    assert structural["taxonomy_mismatch"], "Expected Microbiology vs Ethology mismatch"
    assert structural["verifier_is_pending"], "Expected pending verifier"
    assert structural["has_expert_review_disjunction"], "Expected tier bypass disjunction"
    assert identifiability["max_loglik_spread"] < 1e-12, "Expected zero likelihood separation"
    assert identifiability["max_abs_fisher_determinant"] < 1e-10, "Expected singular FIM"

    report = {
        "problem_id": SPEC["id"],
        "structural_defects": structural,
        "sample_size_ambiguity": sample_ambiguity,
        "parameter_nonidentifiability": identifiability,
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
