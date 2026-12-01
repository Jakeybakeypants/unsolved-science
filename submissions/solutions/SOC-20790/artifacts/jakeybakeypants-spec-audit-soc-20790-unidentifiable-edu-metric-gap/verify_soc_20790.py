"""Spec audit proof for SOC-20790 using pure Python 3.12 stdlib."""

import math
import random
import statistics

SPEC = {
    "id": "SOC-20790",
    "title": "Mathematics Education of Teachers – an Old and Still Open Question",
    "domain": "Social Sciences",
    "field": "Education",
    "subfield": "STEM Education",
    "statement": (
        "Peer-reviewed open frontier (2021, 0 citations) in Education > STEM Education. "
        "Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier3_hybrid_lab",
        "adapter": "protocol_peer_review",
        "verifier_repo": "verifiers/pending/soc-20790",
        "criteria": (
            "Two-stage validation: reproducible in-silico / analytical screening "
            "followed by experimental lab confirmation or expert review."
        ),
    },
}


def ols_solve(x_rows: list[list[float]], y_vals: list[float]) -> list[float]:
    """Solve ordinary least squares via normal equations and Gaussian elimination."""
    p = len(x_rows[0])
    xtx = [[0.0] * p for _ in range(p)]
    xty = [0.0] * p
    for row, yi in zip(x_rows, y_vals):
        for j in range(p):
            rj = row[j]
            xty[j] += rj * yi
            for k in range(p):
                xtx[j][k] += rj * row[k]

    aug = [xtx[i][:] + [xty[i]] for i in range(p)]
    for col in range(p):
        piv = max(range(col, p), key=lambda r: abs(aug[r][col]))
        aug[col], aug[piv] = aug[piv], aug[col]
        diag = aug[col][col]
        if abs(diag) < 1e-12:
            raise ValueError("Singular design matrix")
        for k in range(col, p + 1):
            aug[col][k] /= diag
        for r in range(p):
            if r != col:
                factor = aug[r][col]
                for k in range(col, p + 1):
                    aug[r][k] -= factor * aug[col][k]
    return [aug[i][p] for i in range(p)]


def audit_spec_structure() -> dict[str, bool]:
    """Check structural completeness and tier-adapter alignment of SOC-20790."""
    stmt_lower = SPEC["statement"].lower()
    has_quantitative_observable = any(
        kw in stmt_lower for kw in ("pck", "sck", "effect size", "ate", "rmse", "alpha")
    )
    has_implemented_verifier = not SPEC["verification"]["verifier_repo"].startswith(
        "verifiers/pending/"
    )
    tier_matches_domain = not (
        SPEC["verification"]["tier"] == "tier3_hybrid_lab"
        and SPEC["domain"] == "Social Sciences"
        and "experimental lab" in SPEC["verification"]["criteria"].lower()
        and "sample size" not in stmt_lower
    )
    return {
        "has_quantitative_observable": has_quantitative_observable,
        "has_implemented_verifier": has_implemented_verifier,
        "tier_matches_domain": tier_matches_domain,
    }


def simulate_metric_and_confounding_exploit(n: int = 1200, seed: int = 20790) -> dict[str, float]:
    """Demonstrate sign-reversal and proxy gaming under missing estimand and observable specs."""
    rng = random.Random(seed)
    x_rows: list[list[float]] = []
    y_student: list[float] = []
    y_proxy: list[float] = []
    t_vals: list[int] = []

    true_student_ate = -0.35
    true_proxy_ate = 8.0

    for _ in range(n):
        aptitude = rng.gauss(0.0, 1.0)
        high_ses = 1 if rng.random() < 0.45 else 0
        logit = -1.2 + 1.8 * aptitude + 2.2 * high_ses
        prob_t = 1.0 / (1.0 + math.exp(-logit))
        treated = 1 if rng.random() < prob_t else 0

        student_gain = (
            0.4
            + 1.2 * aptitude
            + 1.6 * high_ses
            + true_student_ate * treated
            + rng.gauss(0.0, 0.4)
        )
        proxy_score = (
            70.0
            + 5.0 * aptitude
            + true_proxy_ate * treated
            + rng.gauss(0.0, 2.0)
        )

        t_vals.append(treated)
        x_rows.append([1.0, float(treated), aptitude, float(high_ses)])
        y_student.append(student_gain)
        y_proxy.append(proxy_score)

    treated_student = [y for y, t in zip(y_student, t_vals) if t == 1]
    control_student = [y for y, t in zip(y_student, t_vals) if t == 0]
    naive_student_diff = statistics.mean(treated_student) - statistics.mean(control_student)

    treated_proxy = [y for y, t in zip(y_proxy, t_vals) if t == 1]
    control_proxy = [y for y, t in zip(y_proxy, t_vals) if t == 0]
    naive_proxy_diff = statistics.mean(treated_proxy) - statistics.mean(control_proxy)

    beta_student = ols_solve(x_rows, y_student)
    beta_proxy = ols_solve(x_rows, y_proxy)

    return {
        "n": float(n),
        "naive_student_diff": naive_student_diff,
        "adjusted_student_ate": beta_student[1],
        "naive_proxy_diff": naive_proxy_diff,
        "adjusted_proxy_ate": beta_proxy[1],
        "sign_flip_gap": naive_student_diff - beta_student[1],
    }


def main() -> None:
    checks = audit_spec_structure()
    metrics = simulate_metric_and_confounding_exploit()
    print("=== SOC-20790 Spec Audit Proof ===")
    for k, v in checks.items():
        print(f"check.{k}: {v}")
    print(f"sample_size: {int(metrics['n'])}")
    print(f"naive_student_gain_diff (unadjusted): {metrics['naive_student_diff']:+.4f}")
    print(f"adjusted_student_gain_ate (controlled): {metrics['adjusted_student_ate']:+.4f}")
    print(f"sign_reversal_magnitude: {metrics['sign_flip_gap']:.4f}")
    print(f"naive_proxy_score_diff (teacher_confidence): {metrics['naive_proxy_diff']:+.4f}")
    print(f"adjusted_proxy_score_ate (teacher_confidence): {metrics['adjusted_proxy_ate']:+.4f}")

    assert not checks["has_quantitative_observable"]
    assert not checks["has_implemented_verifier"]
    assert not checks["tier_matches_domain"]
    assert metrics["naive_student_diff"] > 1.0
    assert metrics["adjusted_student_ate"] < -0.25
    assert metrics["adjusted_proxy_ate"] > 7.0
    print("STATUS: SPEC LOOPHOLE CONFIRMED (unidentifiable estimand, proxy gaming, pending verifier)")


if __name__ == "__main__":
    main()
