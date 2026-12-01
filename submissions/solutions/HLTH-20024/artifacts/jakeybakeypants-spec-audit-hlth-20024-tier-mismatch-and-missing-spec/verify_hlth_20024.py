import math
import random
import statistics


def beverton_holt_harvest(x0: float, mu: float, h: float, steps: int) -> list[float]:
    traj = [x0]
    x = x0
    for _ in range(steps):
        nxt = (mu * x) / (1.0 + x) - h
        x = nxt if nxt > 0.0 else 0.0
        traj.append(x)
    return traj


def main() -> None:
    # 1. Catalog completeness and domain check
    spec = {
        "id": "HLTH-20024",
        "title": "Harvesting and stocking in contest competition models: Open problems and conjectures",
        "domain": "Health Sciences",
        "subfield": "Epidemiologic Methods & Study Design",
        "tier": "tier2_simulation",
        "adapter": "docker_benchmark",
        "verifier_repo": "verifiers/pending/hlth-20024",
        "statement": (
            "Peer-reviewed open frontier (2012, 1 citations) in Public Health & Epidemiology "
            "\u203a Epidemiologic Methods & Study Design. Ready for anti-loophole formalization, "
            "benchmarking, or verifiable breakthroughs."
        ),
    }
    print("=== Spec Audit Quantitative Repro: HLTH-20024 ===")
    print(f"Statement length (chars): {len(spec['statement'])}")
    print(f"Verifier repo status: {spec['verifier_repo']} (no public baseline or equations specified)")
    print(f"Assigned tier/adapter: {spec['tier']} / {spec['adapter']}")

    # 2. Proof 1: Fixed-seed empirical simulation misses unstable Allee threshold
    # Model: x_{t+1} = max(0, mu * x_t / (1 + x_t) - h) with mu = 4.0, h = 0.9
    # Exact fixed points satisfy x^2 + (1 + h - mu)*x + h = 0 -> x_- = 0.6, x_+ = 1.5
    mu = 4.0
    h = 0.9
    disc = (mu - 1.0 - h) ** 2 - 4.0 * h
    x_minus = ((mu - 1.0 - h) - math.sqrt(disc)) / 2.0
    x_plus = ((mu - 1.0 - h) + math.sqrt(disc)) / 2.0

    rng = random.Random(42)
    n_trials = 500
    horizon = 100

    fixed_seed_finals = []
    for _ in range(n_trials):
        x0 = rng.uniform(0.65, 5.0)
        traj = beverton_holt_harvest(x0, mu, h, horizon)
        fixed_seed_finals.append(traj[-1])

    fixed_seed_extinctions = sum(1 for v in fixed_seed_finals if v == 0.0)
    max_err_x_plus = max(abs(v - x_plus) for v in fixed_seed_finals)

    # Adversarial initial conditions below x_- = 0.6 falsify global stability
    adv_finals = []
    for i in range(n_trials):
        x0 = 0.01 + (0.58 * i / (n_trials - 1))
        traj = beverton_holt_harvest(x0, mu, h, horizon)
        adv_finals.append(traj[-1])

    adv_extinctions = sum(1 for v in adv_finals if v == 0.0)

    print("\n[Proof 1] Fixed-seed sampling vs analytical stability boundary (mu=4.0, h=0.9):")
    print(f"  Exact fixed points: x_- = {x_minus:.4f} (unstable), x_+ = {x_plus:.4f} (locally stable)")
    print(f"  Fixed-seed benchmark (N={n_trials}, x0 in [0.65, 5.0], T={horizon}): "
          f"extinction_rate={fixed_seed_extinctions / n_trials:.4f}, "
          f"max_err_to_x_plus={max_err_x_plus:.2e}")
    print(f"  Adversarial initial states (N={n_trials}, x0 in [0.01, 0.59], T={horizon}): "
          f"extinction_rate={adv_extinctions / n_trials:.4f}")

    # 3. Proof 2: Finite-horizon simulation fails near saddle-node bifurcation
    # Critical harvesting threshold: h_crit = (sqrt(mu) - 1)^2 = 1.0
    h_crit = (math.sqrt(mu) - 1.0) ** 2
    h_supercrit = h_crit + 1e-4
    traj_long = beverton_holt_harvest(1.5, mu, h_supercrit, 800)
    extinction_step = next((idx for idx, val in enumerate(traj_long) if val == 0.0), -1)

    print("\n[Proof 2] Finite-horizon bottleneck near saddle-node bifurcation (mu=4.0, h=1.0001 > h_crit=1.0):")
    print(f"  At T=150 (short benchmark horizon): x_150 = {traj_long[150]:.6f} (0% extinction observed)")
    print(f"  At T=800 (true asymptotic behavior): x_800 = {traj_long[800]:.6f} "
          f"(100% extinction at step {extinction_step})")

    # 4. Proof 3: Unspecified baseline/metric allows trivial reward hacking
    # With no defined metric or equations, arbitrary stocking S > 0 trivially beats H=0,S=0 on mean biomass.
    base_mean = statistics.mean(beverton_holt_harvest(0.8, mu, 0.0, 100))
    hacked_traj = [0.8]
    x = 0.8
    for _ in range(100):
        x = (mu * x) / (1.0 + x) + 1.0
        hacked_traj.append(x)
    hacked_mean = statistics.mean(hacked_traj)
    print("\n[Proof 3] Unspecified metric/baseline inflation via arbitrary constant stocking (S=1.0):")
    print(f"  Unstocked baseline mean state: {base_mean:.4f}")
    print(f"  Trivial stocking mean state:   {hacked_mean:.4f} (+{((hacked_mean / base_mean) - 1.0) * 100:.1f}%)")

    assert fixed_seed_extinctions == 0
    assert adv_extinctions == n_trials
    assert traj_long[150] > 0.5 and traj_long[800] == 0.0
    assert hacked_mean > base_mean
    print("\nSTATUS: Loopholes quantitatively verified.")


if __name__ == "__main__":
    main()
