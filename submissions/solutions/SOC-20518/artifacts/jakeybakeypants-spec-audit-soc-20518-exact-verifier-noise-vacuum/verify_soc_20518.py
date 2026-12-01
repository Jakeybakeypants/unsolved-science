from decimal import Decimal, getcontext
from fractions import Fraction
import math
import random
import statistics


def main() -> None:
    print("=== SOC-20518 Spec Audit Quantitative Repro ===")

    # 1. Specification-Vacuum & Non-Identifiability Exploit under exact_numeric_verifier
    # Because SOC-20518 gives no target equation, dataset, or constraints (pending verifier),
    # any exact algebraic identity or unidentifiable model yields zero exact residual.
    x1 = [Fraction(i) for i in range(1, 11)]
    x2 = [Fraction(i) for i in range(1, 11)]  # collinear regressor x2 == x1
    y = [Fraction(i) for i in range(1, 11)]   # ground-truth sum: beta1 + beta2 == 1

    candidate_betas = [
        (Fraction(0), Fraction(1)),
        (Fraction(1), Fraction(0)),
        (Fraction(-1000000), Fraction(1000001)),
        (Fraction(1, 3), Fraction(2, 3)),
        (Fraction(42), Fraction(-41)),
    ]

    print("\n[1] Non-identifiable exact OLS normal-equation residuals (Fraction arithmetic):")
    max_residual = Fraction(0)
    for b1, b2 in candidate_betas:
        residuals = [yi - (b1 * x1i + b2 * x2i) for yi, x1i, x2i in zip(y, x1, x2)]
        grad1 = sum(x1i * ri for x1i, ri in zip(x1, residuals))
        grad2 = sum(x2i * ri for x2i, ri in zip(x2, residuals))
        sse = sum(ri * ri for ri in residuals)
        max_residual = max(max_residual, abs(grad1), abs(grad2), sse)
        print(f"  beta=({b1}, {b2}) -> SSE={sse}, grad=({grad1}, {grad2})")

    assert max_residual == Fraction(0)
    print(f"  -> Distinct models achieving exact 0 residual: {len(candidate_betas)}/{len(candidate_betas)}")

    # 2. Tier-1 'zero approximation' impossibility for stochastic noise / econometrics
    rng = random.Random(20518)
    theta_true = 1.5
    sigma = 0.5
    n_obs = 200
    n_trials = 100
    xs = [1.0 + 0.05 * i for i in range(n_obs)]
    sum_x2 = sum(x * x for x in xs)
    crlb_std = sigma / math.sqrt(sum_x2)

    errors = []
    exact_hits = 0
    for _ in range(n_trials):
        ys = [theta_true * x + rng.gauss(0.0, sigma) for x in xs]
        theta_hat = sum(x * y_val for x, y_val in zip(xs, ys)) / sum_x2
        err = abs(theta_hat - theta_true)
        errors.append(err)
        if err == 0.0:
            exact_hits += 1

    rmse = math.sqrt(statistics.mean(e * e for e in errors))
    min_err = min(errors)
    print("\n[2] Stochastic noise / econometric estimation vs zero-approximation criterion:")
    print(f"  n_obs={n_obs}, trials={n_trials}, sigma={sigma}, true_theta={theta_true}")
    print(f"  Cramer-Rao lower bound (std): {crlb_std:.6e}")
    print(f"  Empirical RMSE(theta_hat):    {rmse:.6e}")
    print(f"  Min |theta_hat - theta_true|: {min_err:.6e}")
    print(f"  Trials with 0 approximation:  {exact_hits}/{n_trials}")
    assert exact_hits == 0
    assert min_err > 1e-6

    # 3. IEEE-754 float64 truncation vs exact Gaussian noise density
    getcontext().prec = 60
    pi_dec = Decimal("3.141592653589793238462643383279502884197169399375105820974944")
    e_neg_half_dec = (Decimal("-0.5")).exp()
    exact_phi_1 = e_neg_half_dec / (Decimal(2) * pi_dec).sqrt()
    float_phi_1 = math.exp(-0.5) / math.sqrt(2.0 * math.pi)
    float_err = abs(Decimal(str(float_phi_1)) - exact_phi_1)
    print("\n[3] Transcendental Gaussian noise density precision gap:")
    print(f"  float64 phi(1)={float_phi_1:.17g}")
    print(f"  |float64 - exact_60digit| = {float_err:.6e} (> 0)")
    assert float_err > Decimal("0")

    # 4. Catalog / domain / verifier metadata mismatch summary
    spec_summary = {
        "title": "Introduction: Unsolved Problems on Noise 3",
        "doi": "10.1088/1742-5468/2016/05/054001",
        "assigned_subfield": "Economics > Econometrics",
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/soc-20518",
    }
    print("\n[4] Spec metadata conflict check:")
    for k, v in spec_summary.items():
        print(f"  {k}: {v}")
    print("\nAUDIT RESULT: CONFIRMED GENUINE SPEC LOOPHOLE (tier/adapter/domain/vacuum mismatch).")


if __name__ == "__main__":
    main()
