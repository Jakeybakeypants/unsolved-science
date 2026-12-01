import json
import math
import random
import statistics

SPEC = {
    "id": "BIO-10052",
    "title": "Learning and memory",
    "domain": "Life Sciences",
    "field": "Biology",
    "subfield": "Microbiology",
    "scinet_subfield_id": "biology__microbiology",
    "statement": (
        "Where do our memories get stored and how are they retrieved again? "
        "How can learning be improved? What is the difference between explicit "
        "and implicit memories? What molecule is responsible for synaptic tagging?"
    ),
    "verification": {
        "tier": "tier3_hybrid_lab",
        "adapter": "protocol_peer_review",
        "verifier_repo": "verifiers/pending/bio-10052",
        "criteria": (
            "Two-stage validation: reproducible in-silico / analytical screening "
            "followed by experimental lab confirmation or expert review."
        ),
    },
    "source_url": "https://en.wikipedia.org/wiki/List_of_unsolved_problems_in_biology#Cognition_and_psychology",
}


def audit_spec_structure(spec: dict) -> dict:
    questions = [q.strip() for q in spec["statement"].split("?") if q.strip()]
    has_numeric_threshold = any(ch.isdigit() for ch in spec["verification"]["criteria"])
    subfield_mismatch = (
        spec["subfield"] == "Microbiology"
        and "Cognition_and_psychology" in spec["source_url"]
    )
    pending_verifier = "pending" in spec["verification"]["verifier_repo"]
    return {
        "bundled_question_count": len(questions),
        "criteria_has_numeric_threshold": has_numeric_threshold,
        "subfield_mismatch": subfield_mismatch,
        "pending_verifier": pending_verifier,
    }


def simulate_stc_ltp(
    delta_t_min: float,
    tau_tag: float,
    hill_n: int,
    half_max_k: float,
    t_end: float = 240.0,
    dt: float = 0.25,
) -> float:
    """Integrate a two-compartment Synaptic Tagging and Capture (STC) ODE."""
    w = 1.0
    w_max = 2.2
    w_base = 1.0
    tau_prp = 40.0
    k_cap = 0.06
    lambda_w = 0.005
    steps = int(t_end / dt)
    for step in range(steps):
        t = step * dt
        tag = math.exp(-t / tau_tag)
        capture_drive = (tag ** hill_n) / ((tag ** hill_n) + (half_max_k ** hill_n))
        if t >= delta_t_min:
            t_rel = t - delta_t_min
            prp = (t_rel / tau_prp) * math.exp(1.0 - t_rel / tau_prp)
        else:
            prp = 0.0
        dw = k_cap * capture_drive * prp * (w_max - w) - lambda_w * (w - w_base)
        w += dt * dw
    return w


def demonstrate_tag_nonidentifiability() -> dict:
    """Show two distinct tag mechanisms yield identical late-LTP trajectories."""
    intervals = [15.0, 30.0, 60.0, 120.0, 180.0]
    max_abs_diff = 0.0
    outputs_a = []
    outputs_b = []
    for dt_stim in intervals:
        # Model A: cooperative dimer tag (tau=90 min, Hill n=2, K=0.5)
        w_a = simulate_stc_ltp(dt_stim, tau_tag=90.0, hill_n=2, half_max_k=0.5)
        # Model B: monomeric fast tag (tau=45 min, Hill n=1, K=0.25)
        w_b = simulate_stc_ltp(dt_stim, tau_tag=45.0, hill_n=1, half_max_k=0.25)
        outputs_a.append(round(w_a, 6))
        outputs_b.append(round(w_b, 6))
        diff = abs(w_a - w_b)
        if diff > max_abs_diff:
            max_abs_diff = diff
    return {
        "intervals_min": intervals,
        "model_a_dimer_tau90_ltp": outputs_a,
        "model_b_monomer_tau45_ltp": outputs_b,
        "max_abs_ltp_difference": max_abs_diff,
    }


def demonstrate_threshold_free_learning_hack(n_candidates: int = 50, n_per_arm: int = 20) -> dict:
    """Show null interventions pass threshold-free 'learning improved' screening."""
    rng = random.Random(20260416)
    positive_candidates = 0
    best_delta = -1e9
    for _ in range(n_candidates):
        ctrl = [rng.gauss(0.0, 1.0) for _ in range(n_per_arm)]
        trt = [rng.gauss(0.0, 1.0) for _ in range(n_per_arm)]
        delta = statistics.mean(trt) - statistics.mean(ctrl)
        if delta > 0.0:
            positive_candidates += 1
        if delta > best_delta:
            best_delta = delta
    return {
        "null_candidates_tested": n_candidates,
        "candidates_showing_positive_improvement": positive_candidates,
        "false_positive_fraction": round(positive_candidates / n_candidates, 3),
        "max_spurious_effect_sd": round(best_delta, 4),
    }


def main() -> None:
    report = {
        "problem_id": SPEC["id"],
        "structural_audit": audit_spec_structure(SPEC),
        "synaptic_tag_nonidentifiability": demonstrate_tag_nonidentifiability(),
        "unconstrained_learning_screening_exploit": demonstrate_threshold_free_learning_hack(),
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
