from fractions import Fraction
import math
import random
import time

SPEC = {
    "id": "SOC-20542",
    "title": "Solving Unsolved Problems in Neuroscience",
    "domain": "Social Sciences",
    "field": "Psychology",
    "subfield": "Cognitive Psychology",
    "statement": "Peer-reviewed open frontier (2019, 0 citations) in Psychology > Cognitive Psychology. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "verifier_repo": "verifiers/pending/soc-20542",
    "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR."
}

def lagrange_eval(xs, ys, x):
    total = Fraction(0, 1)
    n = len(xs)
    for i in range(n):
        term = ys[i]
        for j in range(n):
            if i != j:
                term *= (x - xs[j]) / (xs[i] - xs[j])
        total += term
    return total

def main():
    t0 = time.perf_counter()
    rng = random.Random(42)

    print("=== SOC-20542 Spec Audit Quantitative Repro ===")
    print(f"Problem ID      : {SPEC['id']}")
    print(f"Title           : {SPEC['title']}")
    print(f"Classification  : {SPEC['domain']} / {SPEC['field']} / {SPEC['subfield']}")
    print(f"Verification    : tier={SPEC['tier']}, adapter={SPEC['adapter']}")
    print(f"Verifier Repo   : {SPEC['verifier_repo']}")

    # 1. Structural spec-audit metrics
    has_concrete_observable = False
    has_pending_verifier = "pending" in SPEC["verifier_repo"]
    print(f"Pending verifier: {has_pending_verifier}")
    print(f"Concrete target : {has_concrete_observable} (statement is a generic 20-word catalog template)")

    # 2. Demonstrate exact_numeric_verifier (zero-approximation) gaming & non-identifiability
    # Without a fixed theorem or bounded hypothesis class, an exact rational solver
    # can fit ANY arbitrary dataset (signal or pure noise) with exactly 0 residual error.
    xs = [Fraction(i, 1) for i in range(8)]

    def true_latent_curve(x_val):
        return 50.0 + 10.0 * math.sin(float(x_val) * 0.7)

    ys_signal = [
        Fraction(int(round((true_latent_curve(x) + rng.gauss(0.0, 1.5)) * 1000)), 1000)
        for x in xs
    ]
    ys_noise = [
        Fraction(int(round(rng.uniform(30.0, 70.0) * 1000)), 1000)
        for _ in xs
    ]

    signal_train_residuals = [abs(lagrange_eval(xs, ys_signal, x) - y) for x, y in zip(xs, ys_signal)]
    noise_train_residuals = [abs(lagrange_eval(xs, ys_noise, x) - y) for x, y in zip(xs, ys_noise)]

    max_signal_err = max(signal_train_residuals)
    max_noise_err = max(noise_train_residuals)

    # Out-of-sample evaluation on held-out points shows catastrophic generalization failure
    held_out_xs = [Fraction(15, 2), Fraction(8, 1), Fraction(9, 1)]
    held_out_errors = [
        abs(float(lagrange_eval(xs, ys_signal, x)) - true_latent_curve(x))
        for x in held_out_xs
    ]
    mean_oos_error = sum(held_out_errors) / len(held_out_errors)
    max_oos_error = max(held_out_errors)

    print("\n--- Exact Zero-Approximation Exploit (fractions.Fraction) ---")
    print(f"Max in-sample residual (noisy cognitive signal): {max_signal_err} (float={float(max_signal_err):.6f})")
    print(f"Max in-sample residual (pure random noise)     : {max_noise_err} (float={float(max_noise_err):.6f})")
    print(f"Mean out-of-sample extrapolation error         : {mean_oos_error:.2f}")
    print(f"Max  out-of-sample extrapolation error         : {max_oos_error:.2f}")
    print(f"Elapsed time                                   : {time.perf_counter() - t0:.4f}s")

    assert max_signal_err == Fraction(0, 1)
    assert max_noise_err == Fraction(0, 1)
    assert max_oos_error > 50.0
    print("\nPROOF CONFIRMED: tier1_formal + exact_numeric_verifier without a concrete formal target")
    print("allows exact 0/1 residual fits on both signal and pure noise while failing out-of-sample.")

if __name__ == "__main__":
    main()
