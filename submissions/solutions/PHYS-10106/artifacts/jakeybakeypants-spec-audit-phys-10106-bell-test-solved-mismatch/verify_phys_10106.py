import math
import random


def simulate_detection_loophole(q: float, n_trials: int = 80000, seed: int = 42) -> tuple[float, float, float]:
    rng = random.Random(seed)
    counts = [[0, 0], [0, 0]]
    sums = [[0, 0], [0, 0]]
    alice_det = [0, 0]
    alice_tot = [0, 0]
    bob_det = [0, 0]
    bob_tot = [0, 0]

    for _ in range(n_trials):
        u = rng.random()
        if u < q / 4.0:
            lam = 0
        elif u < q / 2.0:
            lam = 1
        elif u < 3.0 * q / 4.0:
            lam = 2
        elif u < q:
            lam = 3
        else:
            lam = 4

        x = rng.randrange(2)
        y = rng.randrange(2)

        if lam == 0:
            a = 1 if x == 0 else None
            b = 1
        elif lam == 1:
            a = 1 if x == 1 else None
            b = 1 if y == 0 else -1
        elif lam == 2:
            a = 1
            b = 1 if y == 0 else None
        elif lam == 3:
            a = 1 if x == 0 else -1
            b = 1 if y == 1 else None
        else:
            a = 1
            b = 1

        alice_tot[x] += 1
        bob_tot[y] += 1
        if a is not None:
            alice_det[x] += 1
        if b is not None:
            bob_det[y] += 1
        if a is not None and b is not None:
            counts[x][y] += 1
            sums[x][y] += a * b

    s_post = (
        sums[0][0] / counts[0][0]
        + sums[0][1] / counts[0][1]
        + sums[1][0] / counts[1][0]
        - sums[1][1] / counts[1][1]
    )
    eta_a = 0.5 * (alice_det[0] / alice_tot[0] + alice_det[1] / alice_tot[1])
    eta_b = 0.5 * (bob_det[0] / bob_tot[0] + bob_det[1] / bob_tot[1])
    return s_post, eta_a, eta_b


def simulate_signaling_loophole(n_trials: int = 20000, seed: int = 7) -> float:
    rng = random.Random(seed)
    counts = [[0, 0], [0, 0]]
    sums = [[0, 0], [0, 0]]
    for _ in range(n_trials):
        x = rng.randrange(2)
        y = rng.randrange(2)
        a = 1
        b = -1 if (x == 1 and y == 1) else 1
        counts[x][y] += 1
        sums[x][y] += a * b
    return (
        sums[0][0] / counts[0][0]
        + sums[0][1] / counts[0][1]
        + sums[1][0] / counts[1][0]
        - sums[1][1] / counts[1][1]
    )


def simulate_optional_stopping_lhv(n_runs: int = 400, max_trials: int = 400, step: int = 20, seed: int = 99) -> float:
    rng = random.Random(seed)
    false_positives = 0
    for _ in range(n_runs):
        counts = [[0, 0], [0, 0]]
        sums = [[0, 0], [0, 0]]
        violated = False
        for t in range(1, max_trials + 1):
            lam = rng.randrange(2)
            x = rng.randrange(2)
            y = rng.randrange(2)
            a = 1 if (x == 0 or lam == 0) else -1
            b = 1
            counts[x][y] += 1
            sums[x][y] += a * b
            if t % step == 0 and min(counts[0][0], counts[0][1], counts[1][0], counts[1][1]) >= 5:
                s_hat = (
                    sums[0][0] / counts[0][0]
                    + sums[0][1] / counts[0][1]
                    + sums[1][0] / counts[1][0]
                    - sums[1][1] / counts[1][1]
                )
                if s_hat > 2.15:
                    violated = True
                    break
        if violated:
            false_positives += 1
    return false_positives / n_runs


def main() -> None:
    print("=== PHYS-10106 Specification Audit ===")
    print("1. Status contradiction: title='Perform a loophole-free Bell test experiment (1970-2015)', status='open'")
    print("   Statement explicitly cites Oct 2015 (96% CL) and Dec 2015 (>5 sigma) experimental resolutions.")
    print("2. Verifier mismatch: empirical physics experiment assigned tier1_formal / exact_numeric_verifier.")
    print("3. Subfield mismatch: 'Particle & High-Energy Physics' vs source anchor '#General_physics/quantum_physics'.")

    tsirelson = 2.0 * math.sqrt(2.0)
    larsson_eta = (2.0 + math.sqrt(2.0)) / 4.0
    garg_mermin_eta = 2.0 * (math.sqrt(2.0) - 1.0)

    s_full, eta_a1, eta_b1 = simulate_detection_loophole(q=1.0)
    s_thresh, eta_a2, eta_b2 = simulate_detection_loophole(q=0.65)
    s_sig = simulate_signaling_loophole()
    fpr_stop = simulate_optional_stopping_lhv()

    print("\n=== Quantitative Reward-Hacking Proofs (Unconstrained CHSH Verifier) ===")
    print(f"Tsirelson bound: {tsirelson:.4f}; Larsson eta={larsson_eta:.4f}; Garg-Mermin eta={garg_mermin_eta:.4f}")
    print(f"Detection LHV (q=1.00): S_post={s_full:.4f} (>2.0, reaches 4.0) at eta_A={eta_a1:.4f}, eta_B={eta_b1:.4f}")
    print(f"Detection LHV (q=0.65): S_post={s_thresh:.4f} (>Tsirelson) at eta_A={eta_a2:.4f}, eta_B={eta_b2:.4f}")
    print(f"Signaling LHV (no spacelike constraint): S={s_sig:.4f} (eta=1.0000)")
    print(f"Optional-stopping LHV (eta=1.0, no signaling, S_true=2.0): P(S_hat>2.15)={fpr_stop:.3f} (vs 0.04 at 96% CL)")


if __name__ == "__main__":
    main()
