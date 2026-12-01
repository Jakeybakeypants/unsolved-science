from fractions import Fraction
import math

SPEC = {
    "id": "FORM-21306",
    "title": "On the open problem OQ. 562",
    "subfield": "Geometry & Topology",
    "statement": (
        "Peer-reviewed open frontier (2001, 0 citations) in Mathematics > "
        "Geometry & Topology. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21306",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    },
}


def audit_spec_completeness(spec: dict) -> None:
    stmt = spec["statement"]
    ver = spec["verification"]
    relation_tokens = [
        "==",
        "<=",
        ">=",
        "forall",
        "exists",
        "prove",
        "theorem",
        "conjecture",
        "inequality",
    ]
    found_relations = [tok for tok in relation_tokens if tok in stmt.lower()]
    is_pending = ver["verifier_repo"].startswith("verifiers/pending/")
    print("[1] Specification Completeness & Pending Verifier Check")
    print(f"    statement_length_chars = {len(stmt)}")
    print(f"    mathematical_relation_tokens_found = {len(found_relations)}")
    print(f"    verifier_repo = {ver['verifier_repo']} (pending={is_pending})")
    print(f"    compute_runs_on = {ver['compute_runs_on']}")
    assert len(found_relations) == 0
    assert is_pending


def prove_exact_numeric_vs_formal_gap(n_suite: int = 12) -> None:
    # Construct a false geometric-algebraic identity f(t) == g(t) that passes
    # exact rational verification (zero approximation) on all n_suite points
    # t in {1, 2, up to n_suite}, yet fails outside the verification suite.
    suite_points = [Fraction(k, 1) for k in range(1, n_suite + 1)]
    suite_residuals = []
    for t in suite_points:
        g_t = (1 + t * t) ** 2
        vanishing_poly = Fraction(1, 1)
        for k in range(1, n_suite + 1):
            vanishing_poly *= t - k
        f_t = g_t + vanishing_poly
        suite_residuals.append(abs(f_t - g_t))

    max_suite_err = max(suite_residuals)
    passed_suite = sum(1 for r in suite_residuals if r == 0)

    t_out = Fraction(1, 2)
    g_out = (1 + t_out * t_out) ** 2
    vanishing_out = Fraction(1, 1)
    for k in range(1, n_suite + 1):
        vanishing_out *= t_out - k
    f_out = g_out + vanishing_out
    out_err = abs(f_out - g_out)

    print("\n[2] Tier/Adapter Soundness Gap (tier1_formal vs exact_numeric_verifier)")
    print(f"    false_identity_suite_pass = {passed_suite}/{n_suite} ({100.0 * passed_suite / n_suite:.1f}%)")
    print(f"    max_suite_exact_residual = {max_suite_err}")
    print(f"    out_of_suite_point t* = {t_out}: exact_residual = {out_err} ({float(out_err):.6e})")
    assert passed_suite == n_suite and max_suite_err == 0
    assert out_err > 0


def prove_float_vs_zero_approx_mismatch(n_samples: int = 1000) -> None:
    # Under exact_numeric_verifier with 'zero approximation', IEEE-754 floats
    # fail exact zero-residual checks on standard geometric circle coordinates,
    # while rational Fractions pass 100% yet exclude irrational parameters.
    float_failures = 0
    max_float_err = 0.0
    exact_failures = 0

    for k in range(1, n_samples + 1):
        t_frac = Fraction(k, n_samples + 7)
        x_frac = (1 - t_frac * t_frac) / (1 + t_frac * t_frac)
        y_frac = (2 * t_frac) / (1 + t_frac * t_frac)
        if x_frac * x_frac + y_frac * y_frac - 1 != 0:
            exact_failures += 1

        theta = math.pi * k / (n_samples + 1)
        x_flt = math.cos(theta)
        y_flt = math.sin(theta)
        err_flt = abs(x_flt * x_flt + y_flt * y_flt - 1.0)
        if err_flt != 0.0:
            float_failures += 1
        if err_flt > max_float_err:
            max_float_err = err_flt

    print("\n[3] Exact-Algebraic vs Float64 Zero-Approximation Ambiguity")
    print(f"    rational_fraction_exact_failures = {exact_failures}/{n_samples}")
    print(f"    float64_trig_nonzero_residuals = {float_failures}/{n_samples} ({100.0 * float_failures / n_samples:.1f}%)")
    print(f"    max_float64_residual = {max_float_err:.6e}")
    assert exact_failures == 0
    assert float_failures > 0


if __name__ == "__main__":
    audit_spec_completeness(SPEC)
    prove_exact_numeric_vs_formal_gap(n_suite=12)
    prove_float_vs_zero_approx_mismatch(n_samples=1000)
