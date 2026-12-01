import json
import random
import statistics

SPEC = {
    "id": "FORM-21406",
    "title": "The Atari Grand Challenge Dataset",
    "domain": "Formal Sciences",
    "field": "Computer Science",
    "subfield": "Robotics",
    "statement": "Peer-reviewed open frontier (2017, 50 citations) in Computer Science > Robotics. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "verifier_repo": "verifiers/pending/form-21406",
    "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
}


def exact_numeric_verifier(lhs: float, rhs: float, tol: float = 0.0) -> bool:
    return abs(lhs - rhs) <= tol


def audit_spec_fields(spec: dict) -> dict:
    has_pending_verifier = "pending/" in spec["verifier_repo"]
    has_template_statement = "Ready for anti-loophole formalization" in spec["statement"]
    is_empirical_dataset = "Dataset" in spec["title"] and "Atari" in spec["title"]
    is_formal_exact_tier = (
        spec["tier"] == "tier1_formal" and spec["adapter"] == "exact_numeric_verifier"
    )
    domain_mismatch = spec["domain"] == "Formal Sciences" and spec["subfield"] == "Robotics"
    return {
        "has_pending_verifier": has_pending_verifier,
        "has_template_statement": has_template_statement,
        "is_empirical_dataset_under_formal_tier": is_empirical_dataset and is_formal_exact_tier,
        "domain_subfield_mismatch": domain_mismatch,
    }


def demonstrate_trivial_identity_exploit() -> dict:
    n_checks = 100
    passed = 0
    for k in range(1, n_checks + 1):
        lhs = k * (k + 1) // 2
        rhs = sum(range(1, k + 1))
        if exact_numeric_verifier(float(lhs), float(rhs), tol=0.0):
            passed += 1
    return {
        "checks": n_checks,
        "passed_zero_approx": passed,
        "atari_dataset_relevance": 0.0,
    }


def demonstrate_memorization_vs_generalization() -> dict:
    rng = random.Random(2017)
    n_actions = 18
    n_states = 32
    horizon = 200
    n_train_eps = 30
    n_heldout_eps = 50

    expert_pref = [rng.randrange(n_actions) for _ in range(n_states)]

    def sample_trajectory(policy_fn, seed_val: int, sticky_prob: float = 0.25):
        ep_rng = random.Random(seed_val)
        state = ep_rng.randrange(n_states)
        prev_action = 0
        states = []
        intended_actions = []
        executed_actions = []
        total_reward = 0.0
        for step in range(horizon):
            intended = policy_fn(step, state)
            executed = prev_action if ep_rng.random() < sticky_prob else intended
            prev_action = executed
            states.append(state)
            intended_actions.append(intended)
            executed_actions.append(executed)
            if executed == expert_pref[state]:
                total_reward += 1.0
            state = (state * 13 + executed + ep_rng.randrange(3)) % n_states
        return states, intended_actions, executed_actions, total_reward

    _, ref_intended, ref_executed, ref_return = sample_trajectory(
        lambda step, s: expert_pref[s], seed_val=0
    )

    def memorized_policy(step: int, s: int) -> int:
        return ref_intended[step] if step < len(ref_intended) else 0

    counts = [[0] * n_actions for _ in range(n_states)]
    for ep in range(n_train_eps):
        tr_states, _, tr_exec, _ = sample_trajectory(
            lambda step, s: expert_pref[s], seed_val=100 + ep
        )
        for s, a in zip(tr_states, tr_exec):
            counts[s][a] += 1

    learned_table = [max(range(n_actions), key=lambda a: counts[s][a]) for s in range(n_states)]

    def learned_policy(step: int, s: int) -> int:
        return learned_table[s]

    _, _, mem_seed0_exec, mem_seed0_return = sample_trajectory(memorized_policy, seed_val=0)
    mem_seed0_exact_err = abs(mem_seed0_return - ref_return)
    mem_seed0_action_match = sum(
        1 for a, b in zip(mem_seed0_exec, ref_executed) if a == b
    ) / len(ref_executed)

    mem_heldout_returns = []
    mem_heldout_acc = []
    gen_heldout_returns = []
    gen_heldout_acc = []
    gen_exact_matches = 0

    for ep in range(n_heldout_eps):
        test_seed = 1000 + ep
        ho_states, _, _, _ = sample_trajectory(lambda step, s: expert_pref[s], seed_val=test_seed)
        _, m_int, _, m_ret = sample_trajectory(memorized_policy, seed_val=test_seed)
        _, g_int, _, g_ret = sample_trajectory(learned_policy, seed_val=test_seed)

        mem_heldout_returns.append(m_ret)
        gen_heldout_returns.append(g_ret)

        m_match = sum(1 for s, a in zip(ho_states, m_int) if a == expert_pref[s]) / len(ho_states)
        g_match = sum(1 for s, a in zip(ho_states, g_int) if a == expert_pref[s]) / len(ho_states)
        mem_heldout_acc.append(m_match)
        gen_heldout_acc.append(g_match)

        if exact_numeric_verifier(g_ret, ref_return, tol=0.0):
            gen_exact_matches += 1

    return {
        "ref_return": ref_return,
        "memorized_seed0_return_err": mem_seed0_exact_err,
        "memorized_seed0_passes_exact_verifier": exact_numeric_verifier(mem_seed0_return, ref_return, tol=0.0),
        "memorized_seed0_action_match": mem_seed0_action_match,
        "memorized_heldout_mean_return": round(statistics.mean(mem_heldout_returns), 3),
        "memorized_heldout_mean_acc": round(statistics.mean(mem_heldout_acc), 4),
        "generalizing_heldout_mean_return": round(statistics.mean(gen_heldout_returns), 3),
        "generalizing_heldout_std_return": round(statistics.stdev(gen_heldout_returns), 3),
        "generalizing_heldout_mean_acc": round(statistics.mean(gen_heldout_acc), 4),
        "generalizing_heldout_exact_zero_pass_rate": round(gen_exact_matches / n_heldout_eps, 4),
    }


def main() -> None:
    report = {
        "problem_id": SPEC["id"],
        "spec_audit": audit_spec_fields(SPEC),
        "exploit_1_trivial_identity": demonstrate_trivial_identity_exploit(),
        "exploit_2_seed_memorization_vs_stochastic_rl": demonstrate_memorization_vs_generalization(),
    }
    print(json.dumps(report, indent=2))

    assert report["spec_audit"]["has_pending_verifier"]
    assert report["spec_audit"]["is_empirical_dataset_under_formal_tier"]
    assert report["exploit_1_trivial_identity"]["passed_zero_approx"] == 100
    ex2 = report["exploit_2_seed_memorization_vs_stochastic_rl"]
    assert ex2["memorized_seed0_passes_exact_verifier"] is True
    assert ex2["generalizing_heldout_mean_return"] > 5.0 * ex2["memorized_heldout_mean_return"]
    assert ex2["generalizing_heldout_exact_zero_pass_rate"] < 0.25


if __name__ == "__main__":
    main()
