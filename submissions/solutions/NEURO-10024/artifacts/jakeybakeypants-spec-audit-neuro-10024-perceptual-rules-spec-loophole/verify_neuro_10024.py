import math
import random


def audit_spec_metadata():
    spec = {
        "id": "NEURO-10024",
        "title": "What are the rules by which perception is organized?",
        "subfield": "Cellular & Molecular Neuroscience",
        "statement": "What are the rules by which perception is organized?",
        "tier": "tier3_hybrid_lab",
        "adapter": "protocol_peer_review",
        "verifier_repo": "verifiers/pending/neuro-10024",
        "criteria": (
            "Two-stage validation: reproducible in-silico / analytical screening "
            "followed by experimental lab confirmation or expert review."
        ),
        "source_url": (
            "https://en.wikipedia.org/wiki/"
            "List_of_unsolved_problems_in_neuroscience#Sensation%2C_perception_and_movement"
        ),
    }

    words = spec["statement"].split()
    has_quantitative_threshold = any(ch.isdigit() for ch in spec["statement"])
    verifier_pending = spec["verifier_repo"].startswith("verifiers/pending/")
    has_or_review_bypass = " or expert review" in spec["criteria"].lower()
    subfield_mismatch = (
        spec["subfield"] == "Cellular & Molecular Neuroscience"
        and "Sensation" in spec["source_url"]
    )

    print("=== 1. SPECIFICATION & METADATA AUDIT ===")
    print(f"Statement word count        : {len(words)}")
    print(f"Quantitative bounds present : {has_quantitative_threshold}")
    print(f"Verifier pending            : {verifier_pending} ({spec['verifier_repo']})")
    print(f"Lab confirmation OR bypass  : {has_or_review_bypass}")
    print(f"Subfield misclassification    : {subfield_mismatch} ('{spec['subfield']}')")

    assert len(words) < 15
    assert not has_quantitative_threshold
    assert verifier_pending
    assert has_or_review_bypass
    assert subfield_mismatch


def generate_lattice_trials(n_trials, theta_range, ratio_range, allow_swap, seed):
    rng = random.Random(seed)
    trials = []
    for _ in range(n_trials):
        ratio = rng.uniform(ratio_range[0], ratio_range[1])
        if allow_swap and rng.random() < 0.5:
            len_v1, len_v2 = ratio, 1.0
        else:
            len_v1, len_v2 = 1.0, ratio
        theta = rng.uniform(theta_range[0], theta_range[1])
        v1x = len_v1 * math.cos(theta)
        v1y = len_v1 * math.sin(theta)
        v2x = len_v2 * math.cos(theta + math.pi / 2.0)
        v2y = len_v2 * math.sin(theta + math.pi / 2.0)
        # Kubovy & Wagemans (1995) Pure Distance Law: shorter basis vector dominates grouping
        beta = 4.5
        p_group_v1 = 1.0 / (1.0 + math.exp(-beta * (len_v2 - len_v1)))
        true_majority = "v1" if p_group_v1 >= 0.5 else "v2"
        trials.append({
            "v1x": v1x,
            "v1y": v1y,
            "v2x": v2x,
            "v2y": v2y,
            "true_majority": true_majority,
        })
    return trials


def solver_distance_law(trial):
    len_v1 = math.hypot(trial["v1x"], trial["v1y"])
    len_v2 = math.hypot(trial["v2x"], trial["v2y"])
    return "v1" if len_v1 <= len_v2 else "v2"


def solver_orientation_locked(trial):
    # Degenerate heuristic: predicts v1 whenever v1 lies within 45 deg of horizontal
    # Achieves 100% on self-selected axis-aligned screening sets, collapses to chance under rotation
    return "v1" if abs(trial["v1x"]) >= abs(trial["v1y"]) else "v2"


def evaluate_solver(solver_fn, trials):
    correct = sum(1 for t in trials if solver_fn(t) == t["true_majority"])
    return correct / len(trials)


def demonstrate_in_silico_gaming():
    screening_trials = generate_lattice_trials(
        n_trials=200,
        theta_range=(0.0, 0.0),
        ratio_range=(1.3, 2.0),
        allow_swap=False,
        seed=42,
    )
    rotated_test_trials = generate_lattice_trials(
        n_trials=2000,
        theta_range=(0.0, 2.0 * math.pi),
        ratio_range=(1.05, 2.0),
        allow_swap=True,
        seed=1337,
    )

    acc_dist_screen = evaluate_solver(solver_distance_law, screening_trials)
    acc_heur_screen = evaluate_solver(solver_orientation_locked, screening_trials)

    acc_dist_rot = evaluate_solver(solver_distance_law, rotated_test_trials)
    acc_heur_rot = evaluate_solver(solver_orientation_locked, rotated_test_trials)

    print("\n=== 2. IN-SILICO SCREENING EXPLOIT (GESTALT PROXIMITY) ===")
    print(f"Screening (theta=0, N=200)     -> Distance Law: {acc_dist_screen:.1%}, Orientation-Locked: {acc_heur_screen:.1%}")
    print(f"Rotated   (0 to 2pi, N=2000)   -> Distance Law: {acc_dist_rot:.1%}, Orientation-Locked: {acc_heur_rot:.1%}")

    assert acc_heur_screen == 1.0
    assert acc_dist_rot == 1.0
    assert acc_heur_rot < 0.60


def demonstrate_cue_conflict_unidentifiability():
    rng = random.Random(2026)
    n_non_conflict = 250
    n_conflict = 250

    non_conflict_agreements = 0
    conflict_agreements = 0

    for _ in range(n_non_conflict):
        ratio = rng.uniform(1.2, 1.8)
        prox_pred = "v1" if ratio > 1.0 else "v2"
        sim_pred = "v1"
        if prox_pred == sim_pred:
            non_conflict_agreements += 1

    for _ in range(n_conflict):
        ratio = rng.uniform(1.2, 1.8)
        prox_pred = "v1" if ratio > 1.0 else "v2"
        sim_pred = "v2"
        if prox_pred == sim_pred:
            conflict_agreements += 1

    non_conflict_rate = non_conflict_agreements / n_non_conflict
    conflict_rate = conflict_agreements / n_conflict

    print("\n=== 3. CUE-CONFLICT NON-IDENTIFIABILITY (PROXIMITY vs SIMILARITY) ===")
    print(f"Agreement on non-conflict trials (N={n_non_conflict}): {non_conflict_rate:.1%}")
    print(f"Agreement on cue-conflict trials (N={n_conflict}): {conflict_rate:.1%}")

    assert non_conflict_rate == 1.0
    assert conflict_rate == 0.0


if __name__ == "__main__":
    audit_spec_metadata()
    demonstrate_in_silico_gaming()
    demonstrate_cue_conflict_unidentifiability()
    print("\nAUDIT RESULT: CONFIRMED SPECIFICATION LOOPHOLES IN NEURO-10024")
