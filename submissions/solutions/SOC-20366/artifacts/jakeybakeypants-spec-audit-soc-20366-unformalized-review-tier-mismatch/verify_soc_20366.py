import math
import random
import statistics

SPEC = {
    "id": "SOC-20366",
    "title": (
        "Grand Challenges Viewed through the Pragmatist Lens of the Economies of Worth: "
        "A Multidisciplinary Review and Framework for the Conduct of Moral Work in Pluralistic Settings"
    ),
    "domain": "Social Sciences",
    "field": "Business & Management",
    "subfield": "Organizational Behavior & Human Resources",
    "statement": (
        "Peer-reviewed open frontier (2024, 12 citations) in Business & Management > "
        "Organizational Behavior & Human Resources. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier3_hybrid_lab",
        "adapter": "protocol_peer_review",
        "verifier_repo": "verifiers/pending/soc-20366",
        "criteria": (
            "Two-stage validation: reproducible in-silico / analytical screening "
            "followed by experimental lab confirmation or expert review."
        ),
    },
}


def pearson_corr(xs, ys):
    mx = statistics.mean(xs)
    my = statistics.mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den_x = math.sqrt(sum((x - mx) ** 2 for x in xs))
    den_y = math.sqrt(sum((y - my) ** 2 for y in ys))
    return num / (den_x * den_y)


def shannon_entropy(weights):
    total = sum(weights)
    probs = [w / total for w in weights]
    return -sum(p * math.log(p) for p in probs if p > 0.0)


def dominance_share(weights):
    total = sum(weights)
    return max(weights) / total


def main():
    print("=== SOC-20366 Spec Audit Verification ===")

    title_lower = SPEC["title"].lower()
    stmt_lower = SPEC["statement"].lower()
    criteria_lower = SPEC["verification"]["criteria"].lower()

    is_review_paper = ("review" in title_lower) and ("framework" in title_lower)
    is_boilerplate_stmt = "ready for anti-loophole formalization" in stmt_lower
    is_pending_verifier = "pending" in SPEC["verification"]["verifier_repo"].lower()
    tier_lab_mismatch = (
        SPEC["verification"]["tier"] == "tier3_hybrid_lab"
        and "experimental lab confirmation" in criteria_lower
        and SPEC["domain"] == "Social Sciences"
    )

    print(f"Review/framework paper without concrete open problem: {is_review_paper}")
    print(f"Boilerplate catalog statement (chars={len(SPEC['statement'])}): {is_boilerplate_stmt}")
    print(f"Pending/unimplemented verifier repo: {is_pending_verifier}")
    print(f"Tier3 hybrid-lab mismatch on conceptual review: {tier_lab_mismatch}")

    # Simulate N=100 organizational moral-work cases scored across 6 Economies of Worth
    # (inspired, domestic, fame, civic, market, industrial).
    rng = random.Random(20366)
    n_cases = 100
    cases = []
    for _ in range(n_cases):
        alpha = rng.choice([0.3, 1.0, 5.0])
        raw = [rng.gammavariate(alpha, 1.0) for _ in range(6)]
        cases.append(raw)

    pluralism_scores = [shannon_entropy(c) for c in cases]
    dominance_scores = [dominance_share(c) for c in cases]

    # Without a fixed observable or threshold in SOC-20366, two opposite theoretical
    # operationalizations can both pick self-serving thresholds and pass 100% of cases.
    tau_pluralism = min(pluralism_scores)
    tau_dominance = min(dominance_scores)
    pass_pluralism = sum(1 for s in pluralism_scores if s >= tau_pluralism) / n_cases
    pass_dominance = sum(1 for s in dominance_scores if s >= tau_dominance) / n_cases

    corr = pearson_corr(pluralism_scores, dominance_scores)

    top15_pluralism = set(
        sorted(range(n_cases), key=lambda i: pluralism_scores[i], reverse=True)[:15]
    )
    top15_dominance = set(
        sorted(range(n_cases), key=lambda i: dominance_scores[i], reverse=True)[:15]
    )
    top15_overlap = len(top15_pluralism & top15_dominance)

    print(f"Opposite rubric A (Pluralism Entropy) pass rate: {pass_pluralism * 100:.1f}%")
    print(f"Opposite rubric B (Hegemonic Dominance) pass rate: {pass_dominance * 100:.1f}%")
    print(f"Pearson correlation between Rubric A and Rubric B: {corr:.4f}")
    print(f"Top-15 case overlap between Rubric A and Rubric B: {top15_overlap}/15")

    # Without a pre-registered held-out benchmark, an unconstrained 1-NN in-silico
    # screener achieves 100% in-sample accuracy on pure random binary labels.
    train_x = cases[:60]
    train_y = [rng.randint(0, 1) for _ in range(60)]
    test_x = cases[60:]
    test_y = [rng.randint(0, 1) for _ in range(40)]

    def predict_1nn(x_query, ref_x, ref_y):
        best_i = min(
            range(len(ref_x)),
            key=lambda i: sum((a - b) ** 2 for a, b in zip(x_query, ref_x[i])),
        )
        return ref_y[best_i]

    in_sample_acc = sum(
        1 for x, y in zip(train_x, train_y) if predict_1nn(x, train_x, train_y) == y
    ) / len(train_x)
    out_sample_acc = sum(
        1 for x, y in zip(test_x, test_y) if predict_1nn(x, train_x, train_y) == y
    ) / len(test_x)

    print(f"Random-label 1-NN in-sample screening accuracy: {in_sample_acc * 100:.1f}%")
    print(f"Random-label 1-NN held-out accuracy: {out_sample_acc * 100:.1f}%")

    assert is_review_paper and is_boilerplate_stmt and is_pending_verifier and tier_lab_mismatch
    assert pass_pluralism == 1.0 and pass_dominance == 1.0
    assert corr < -0.85 and top15_overlap == 0
    assert in_sample_acc == 1.0 and out_sample_acc < 0.75
    print("AUDIT_RESULT: CONFIRMED_SPEC_LOOPHOLE")


if __name__ == "__main__":
    main()
