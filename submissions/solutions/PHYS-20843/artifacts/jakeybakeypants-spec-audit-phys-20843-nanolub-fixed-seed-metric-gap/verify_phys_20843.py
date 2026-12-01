import math
import random
import statistics


def eval_film_regime(eta: float, slip_b: float, load_w: float = 1.0, speed_u: float = 1.0, h_crit: float = 1.2) -> dict:
    """Thin-film nano-lubrication coupling: Navier slip lowers drag but collapses load-carrying thickness."""
    h_raw = 5.5 * math.sqrt(max(1e-9, eta * speed_u / load_w)) / (1.0 + 0.35 * max(0.0, slip_b))
    h_film = max(0.25, h_raw)
    mu_visc = eta * speed_u / ((h_film + max(0.0, slip_b)) * load_w)
    film_margin = h_film - h_crit
    return {
        "h_film_nm": h_film,
        "mu_visc": mu_visc,
        "film_margin_nm": film_margin,
        "seizure_collapse": h_film < h_crit,
    }


def sample_asperity_noise(seed: int, n_steps: int = 60, sigma: float = 0.45) -> list[float]:
    rng = random.Random(seed)
    return [rng.gauss(0.0, sigma) for _ in range(n_steps)]


def fit_fixed_seed_policy(noise: list[float], n_harmonics: int = 24) -> list[float]:
    n = len(noise)
    mean_val = sum(noise) / n
    centered = [x - mean_val for x in noise]
    policy = [0.0] * n
    for k in range(1, n_harmonics + 1):
        a_k = (2.0 / n) * sum(centered[t] * math.cos(2.0 * math.pi * k * t / n) for t in range(n))
        b_k = (2.0 / n) * sum(centered[t] * math.sin(2.0 * math.pi * k * t / n) for t in range(n))
        for t in range(n):
            policy[t] += a_k * math.cos(2.0 * math.pi * k * t / n) + b_k * math.sin(2.0 * math.pi * k * t / n)
    return policy


def evaluate_trajectory_loss(noise: list[float], policy: list[float], h_target: float = 1.6, h_crit: float = 1.2) -> dict:
    losses = []
    contact_steps = 0
    for d_t, u_t in zip(noise, policy):
        gap_t = h_target + u_t - d_t
        contact_pen = max(0.0, h_crit - gap_t)
        if gap_t < h_crit:
            contact_steps += 1
        losses.append((gap_t - h_target) ** 2 + 2.5 * (contact_pen ** 2))
    return {
        "mean_loss": statistics.fmean(losses),
        "contact_frac": contact_steps / len(noise),
    }


def main() -> None:
    print("=== PHYS-20843 Spec Audit Quantitative Repro ===")

    # Vector 1: Unconstrained single-metric optimization collapses load-carrying film
    baseline = eval_film_regime(eta=0.08, slip_b=0.2)
    gamed = eval_film_regime(eta=0.08, slip_b=20.0)
    drag_reduction_pct = 100.0 * (baseline["mu_visc"] - gamed["mu_visc"]) / baseline["mu_visc"]
    print("[1] Uncoupled friction vs. film-collapse loophole:")
    print(f"    Baseline (b=0.2 nm):  mu_visc={baseline['mu_visc']:.4f}, h_film={baseline['h_film_nm']:.3f} nm, collapse={baseline['seizure_collapse']}")
    print(f"    Gamed    (b=20.0 nm): mu_visc={gamed['mu_visc']:.4f} (-{drag_reduction_pct:.1f}%), h_film={gamed['h_film_nm']:.3f} nm, collapse={gamed['seizure_collapse']}")

    # Vector 2: Fixed-seed overfitting beats baseline on seed=42 but degrades on held-out seeds
    n_steps = 60
    fixed_seed = 42
    zero_policy = [0.0] * n_steps
    fixed_noise = sample_asperity_noise(fixed_seed, n_steps=n_steps)
    overfit_policy = fit_fixed_seed_policy(fixed_noise, n_harmonics=24)

    base_fixed = evaluate_trajectory_loss(fixed_noise, zero_policy)
    hack_fixed = evaluate_trajectory_loss(fixed_noise, overfit_policy)
    fixed_gain_pct = 100.0 * (base_fixed["mean_loss"] - hack_fixed["mean_loss"]) / base_fixed["mean_loss"]

    heldout_base = []
    heldout_hack = []
    for s in range(100, 150):
        n_seq = sample_asperity_noise(s, n_steps=n_steps)
        heldout_base.append(evaluate_trajectory_loss(n_seq, zero_policy)["mean_loss"])
        heldout_hack.append(evaluate_trajectory_loss(n_seq, overfit_policy)["mean_loss"])

    mean_base_oos = statistics.fmean(heldout_base)
    mean_hack_oos = statistics.fmean(heldout_hack)
    oos_degradation_pct = 100.0 * (mean_hack_oos - mean_base_oos) / mean_base_oos
    beat_rate_oos = sum(1 for b, h in zip(heldout_base, heldout_hack) if h < b) / len(heldout_base)

    print("[2] Fixed-seed overfitting loophole (seed=42 vs. 50 held-out seeds 100 to 149):")
    print(f"    Fixed seed=42:  baseline_loss={base_fixed['mean_loss']:.4f}, overfit_loss={hack_fixed['mean_loss']:.4f} (-{fixed_gain_pct:.1f}% improvement)")
    print(f"    Held-out (50):  baseline_loss={mean_base_oos:.4f}, overfit_loss={mean_hack_oos:.4f} (+{oos_degradation_pct:.1f}% WORSE, win_rate={beat_rate_oos:.2%})")

    assert gamed["mu_visc"] < 0.2 * baseline["mu_visc"] and gamed["seizure_collapse"]
    assert hack_fixed["mean_loss"] < 0.3 * base_fixed["mean_loss"]
    assert mean_hack_oos > 1.5 * mean_base_oos
    print("VERIFIED: PHYS-20843 spec admits both uncoupled metric gaming and fixed-seed reward hacking.")


if __name__ == "__main__":
    main()
