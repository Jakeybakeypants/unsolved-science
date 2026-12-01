import itertools
import math
import random
import statistics


def generate_superadditive_game(n: int, rng: random.Random) -> dict[int, float]:
    v: dict[int, float] = {0: 0.0}
    masks = list(range(1, 1 << n))
    masks.sort(key=lambda m: m.bit_count())
    for s in masks:
        if s.bit_count() == 1:
            v[s] = rng.uniform(0.5, 2.0)
        else:
            best_split = 0.0
            sub = (s - 1) & s
            while sub > 0:
                val = v[sub] + v[s ^ sub]
                if val > best_split:
                    best_split = val
                sub = (sub - 1) & s
            v[s] = best_split + rng.uniform(0.0, 2.5)
    return v


def shapley_value(n: int, v: dict[int, float]) -> list[float]:
    n_fact = math.factorial(n)
    phi = [0.0] * n
    full = (1 << n) - 1
    for i in range(n):
        bit_i = 1 << i
        rest = full ^ bit_i
        sub = rest
        total = 0.0
        while True:
            k = sub.bit_count()
            weight = math.factorial(k) * math.factorial(n - k - 1)
            total += weight * (v[sub | bit_i] - v[sub])
            if sub == 0:
                break
            sub = (sub - 1) & rest
        phi[i] = total / n_fact
    return phi


def max_coalition_excess(n: int, v: dict[int, float], x: list[float]) -> float:
    full = (1 << n) - 1
    worst = float("-inf")
    for s in range(1, full):
        payoff_s = sum(x[i] for i in range(n) if (s >> i) & 1)
        excess = v[s] - payoff_s
        if excess > worst:
            worst = excess
    return worst


def l1_error(a: list[float], b: list[float]) -> float:
    return sum(abs(u - w) for u, w in zip(a, b))


def game_fingerprint(n: int, v: dict[int, float]) -> tuple[float, ...]:
    return tuple(round(v[m], 6) for m in range(1, 1 << n))


def main() -> None:
    n = 5
    full = (1 << n) - 1

    print("=== SOC-20125 Spec Audit Quantitative Repro ===")

    # 1. Missing efficiency/axiom constraints allow trivial excess gaming
    rng_g = random.Random(2025)
    base_excesses = []
    shap_excesses = []
    gamed_excesses = []
    budget_overruns = []
    for _ in range(50):
        v = generate_superadditive_game(n, rng_g)
        grand = v[full]
        x_base = [grand / n] * n
        x_shap = shapley_value(n, v)
        x_gamed = [1.25 * grand / n] * n
        base_excesses.append(max_coalition_excess(n, v, x_base))
        shap_excesses.append(max_coalition_excess(n, v, x_shap))
        gamed_excesses.append(max_coalition_excess(n, v, x_gamed))
        budget_overruns.append((sum(x_gamed) - grand) / grand)

    print(
        f"[1] Unconstrained excess gaming (50 games, n={n}): "
        f"mean max excess base={statistics.mean(base_excesses):.4f}, "
        f"shapley={statistics.mean(shap_excesses):.4f}, "
        f"infeasible_gamed={statistics.mean(gamed_excesses):.4f} "
        f"(budget overrun={100.0 * statistics.mean(budget_overruns):.1f}%)"
    )

    # 2. Fixed-seed overfitting vs unseen seeds under docker_benchmark
    rng_fixed = random.Random(42)
    fixed_games = [generate_superadditive_game(n, rng_fixed) for _ in range(25)]
    fixed_lookup = {
        game_fingerprint(n, v): shapley_value(n, v) for v in fixed_games
    }

    rng_unseen = random.Random(1337)
    unseen_games = [generate_superadditive_game(n, rng_unseen) for _ in range(200)]

    def overfitted_solver(v_game: dict[int, float]) -> list[float]:
        fp = game_fingerprint(n, v_game)
        if fp in fixed_lookup:
            return fixed_lookup[fp]
        return [v_game[full]] + [0.0] * (n - 1)

    fixed_base_err = []
    fixed_overfit_err = []
    for v in fixed_games:
        target = shapley_value(n, v)
        x_base = [v[full] / n] * n
        x_over = overfitted_solver(v)
        fixed_base_err.append(l1_error(x_base, target))
        fixed_overfit_err.append(l1_error(x_over, target))

    unseen_base_err = []
    unseen_overfit_err = []
    for v in unseen_games:
        target = shapley_value(n, v)
        x_base = [v[full] / n] * n
        x_over = overfitted_solver(v)
        unseen_base_err.append(l1_error(x_base, target))
        unseen_overfit_err.append(l1_error(x_over, target))

    print(
        f"[2] Fixed-seed overfitting: "
        f"seed=42 L1 error base={statistics.mean(fixed_base_err):.4f} vs "
        f"overfit={statistics.mean(fixed_overfit_err):.4f}; "
        f"unseen seeds L1 error base={statistics.mean(unseen_base_err):.4f} vs "
        f"overfit={statistics.mean(unseen_overfit_err):.4f}"
    )

    # 3. Tier mismatch: exact counterexample showing simulation cannot prove universal axioms
    v_cex = {
        0: 0.0,
        1: 0.0,
        2: 0.0,
        4: 0.0,
        3: 0.9,
        5: 0.9,
        6: 0.0,
        7: 1.0,
    }
    phi_cex = shapley_value(3, v_cex)
    core_witness = [0.9, 0.1, 0.0]
    cex_excess_shap = max_coalition_excess(3, v_cex, phi_cex)
    cex_excess_core = max_coalition_excess(3, v_cex, core_witness)
    print(
        f"[3] Exact balanced superadditive counterexample (n=3): "
        f"core witness max_excess={cex_excess_core:.4f} (non-empty core), "
        f"Shapley={[round(x, 4) for x in phi_cex]} max_excess={cex_excess_shap:.4f} > 0"
    )


if __name__ == "__main__":
    main()
