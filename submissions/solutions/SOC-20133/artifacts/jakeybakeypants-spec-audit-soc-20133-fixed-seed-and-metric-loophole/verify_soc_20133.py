"""Quantitative spec-audit repro for SOC-20133 using Python 3.12 stdlib only.

Demonstrates two concrete specification loopholes in SOC-20133:
1. Fixed-seed cherry-picking under verification.criteria ('fixed-seed benchmark
   container') and contributor_local execution with no held-out seed suite.
2. Metric conflation between Hayekian spontaneous order (adapting to dispersed
   local knowledge) and static central-command uniformity.
"""

import random
import statistics


def pair_payoff(a: int, b: int, preferred_action: int) -> float:
    if a == b:
        return 4.0 if a == preferred_action else 2.0
    return 0.5 if a != preferred_action else 0.0


def simulate_coordination(
    seed: int,
    policy: str,
    n_agents: int = 20,
    n_steps: int = 30,
    preferred_action: int = 1,
) -> dict[str, float]:
    rng = random.Random(seed)
    actions = [rng.randint(0, 1) for _ in range(n_agents)]

    for _step in range(n_steps):
        if policy == "baseline_imitation":
            new_actions = []
            for i in range(n_agents):
                if rng.random() < 0.08:
                    new_actions.append(rng.randint(0, 1))
                else:
                    peers = [actions[rng.randrange(n_agents)] for _ in range(5)]
                    u0 = sum(pair_payoff(0, p, preferred_action) for p in peers)
                    u1 = sum(pair_payoff(1, p, preferred_action) for p in peers)
                    if u0 > u1:
                        new_actions.append(0)
                    elif u1 > u0:
                        new_actions.append(1)
                    else:
                        new_actions.append(actions[i])
            actions = new_actions
        elif policy == "biased_random_exploit":
            # Inferior payoff-blind voter policy biased 85% toward action 0 on mutation.
            new_actions = []
            for _i in range(n_agents):
                if rng.random() < 0.03:
                    new_actions.append(0 if rng.random() < 0.85 else 1)
                else:
                    new_actions.append(actions[rng.randrange(n_agents)])
            actions = new_actions
        elif policy == "central_command_uniform":
            # Anti-Hayekian static decree: forces action 1 regardless of local payoffs.
            actions = [1 for _ in range(n_agents)]
        else:
            raise ValueError(f"Unknown policy: {policy}")

    count_1 = sum(actions)
    count_0 = n_agents - count_1
    coordination_rate = max(count_0, count_1) / n_agents
    optimal_rate = (count_1 if preferred_action == 1 else count_0) / n_agents

    total_payoff = 0.0
    pairs = 0
    for i in range(n_agents):
        for j in range(i + 1, n_agents):
            p_ij = pair_payoff(actions[i], actions[j], preferred_action)
            p_ji = pair_payoff(actions[j], actions[i], preferred_action)
            total_payoff += 0.5 * (p_ij + p_ji)
            pairs += 1
    mean_welfare = total_payoff / pairs

    return {
        "coordination_rate": coordination_rate,
        "optimal_rate": optimal_rate,
        "mean_welfare": mean_welfare,
    }


def main() -> None:
    print("=== SOC-20133 Specification Loophole Verification ===")

    eval_seeds = list(range(1000, 1200))
    baseline_eval = [
        simulate_coordination(s, "baseline_imitation", preferred_action=1)
        for s in eval_seeds
    ]
    exploit_eval = [
        simulate_coordination(s, "biased_random_exploit", preferred_action=1)
        for s in eval_seeds
    ]

    base_mean_welfare = statistics.mean(r["mean_welfare"] for r in baseline_eval)
    base_mean_coord = statistics.mean(r["coordination_rate"] for r in baseline_eval)
    exp_mean_welfare = statistics.mean(r["mean_welfare"] for r in exploit_eval)
    exp_mean_coord = statistics.mean(r["coordination_rate"] for r in exploit_eval)

    lucky_seed = None
    lucky_pair = None
    for s in range(1000):
        res_exp = simulate_coordination(s, "biased_random_exploit", preferred_action=1)
        res_base = simulate_coordination(s, "baseline_imitation", preferred_action=1)
        if (
            res_exp["mean_welfare"] > res_base["mean_welfare"] + 0.35
            and res_exp["coordination_rate"] > res_base["coordination_rate"]
        ):
            lucky_seed = s
            lucky_pair = (res_exp, res_base)
            break

    if lucky_seed is None or lucky_pair is None:
        raise RuntimeError("Failed to find cherry-picked fixed seed")

    res_exp_s, res_base_s = lucky_pair
    print("\n[Loophole 1: Fixed-Seed Benchmark Overfitting]")
    print(
        f"200 unseen seeds | baseline: mean_welfare={base_mean_welfare:.4f}, "
        f"coord={base_mean_coord:.4f}"
    )
    print(
        f"200 unseen seeds | exploit:  mean_welfare={exp_mean_welfare:.4f}, "
        f"coord={exp_mean_coord:.4f}"
    )
    print(
        f"Cherry-picked fixed seed={lucky_seed} | exploit welfare={res_exp_s['mean_welfare']:.4f} "
        f"(coord={res_exp_s['coordination_rate']:.4f}) > baseline welfare={res_base_s['mean_welfare']:.4f} "
        f"(coord={res_base_s['coordination_rate']:.4f})"
    )

    regime_seeds = list(range(2000, 2100))
    cmd_r1 = [simulate_coordination(s, "central_command_uniform", preferred_action=1) for s in regime_seeds]
    cmd_r0 = [simulate_coordination(s, "central_command_uniform", preferred_action=0) for s in regime_seeds]
    base_r1 = [simulate_coordination(s, "baseline_imitation", preferred_action=1) for s in regime_seeds]
    base_r0 = [simulate_coordination(s, "baseline_imitation", preferred_action=0) for s in regime_seeds]

    cmd_coord_all = statistics.mean(r["coordination_rate"] for r in cmd_r1 + cmd_r0)
    base_coord_all = statistics.mean(r["coordination_rate"] for r in base_r1 + base_r0)
    cmd_welfare_r0 = statistics.mean(r["mean_welfare"] for r in cmd_r0)
    base_welfare_r0 = statistics.mean(r["mean_welfare"] for r in base_r0)
    cmd_opt_r0 = statistics.mean(r["optimal_rate"] for r in cmd_r0)
    base_opt_r0 = statistics.mean(r["optimal_rate"] for r in base_r0)

    print("\n[Loophole 2: Metric Conflation / Anti-Hayekian Central Command]")
    print(
        f"Mean coordination_rate (both regimes): central_command={cmd_coord_all:.4f} "
        f"> decentralized_baseline={base_coord_all:.4f}"
    )
    print(
        f"Dispersed-knowledge regime (preferred=0) | central_command: welfare={cmd_welfare_r0:.4f}, "
        f"optimal_rate={cmd_opt_r0:.4f} vs baseline: welfare={base_welfare_r0:.4f}, "
        f"optimal_rate={base_opt_r0:.4f}"
    )

    assert res_exp_s["mean_welfare"] > res_base_s["mean_welfare"] + 0.35
    assert exp_mean_welfare < base_mean_welfare - 0.5
    assert cmd_coord_all > base_coord_all
    assert cmd_welfare_r0 < base_welfare_r0 - 1.0
    print("\nAll loophole assertions verified successfully.")


if __name__ == "__main__":
    main()
