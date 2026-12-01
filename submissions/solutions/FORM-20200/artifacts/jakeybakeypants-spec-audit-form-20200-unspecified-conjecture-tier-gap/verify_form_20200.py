from fractions import Fraction
import math

SPEC = {
    "id": "FORM-20200",
    "title": "Open Problems and Conjectures",
    "subfield": "Dynamical Systems",
    "publication_year": 2004,
    "cited_by_count": 20,
    "statement": (
        "Peer-reviewed open frontier (2004, 20 citations) in Mathematics "
        "> Dynamical Systems. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "verifier_repo": "verifiers/pending/form-20200",
    "criteria": (
        "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
        "verification with zero approximation, submitted via reproducible PR."
    ),
}


def audit_spec_completeness(spec: dict) -> dict:
    math_tokens = ["=", "<", ">", "forall", "exists", "lim", "x_", "f("]
    cleaned_stmt = spec["statement"].replace("Mathematics > Dynamical Systems", "")
    token_hits = sum(cleaned_stmt.count(tok) for tok in math_tokens)
    is_pending_verifier = spec["verifier_repo"].startswith("verifiers/pending/")
    allows_numeric_fallback = "or exact algebraic/numeric verification" in spec["criteria"]
    return {
        "statement_chars": len(spec["statement"]),
        "math_token_hits": token_hits,
        "is_pending_verifier": is_pending_verifier,
        "allows_numeric_fallback": allows_numeric_fallback,
    }


def demo_delayed_blowup(horizon_limit: int, critical_m: int) -> dict:
    x = Fraction(1, 1)
    eps = Fraction(1, critical_m)
    passed_steps = 0
    blowup_step = None
    for n in range(critical_m + 5):
        denom = Fraction(1, 1) - eps * x
        if denom == 0:
            blowup_step = n + 1
            break
        x = x / denom
        if n < horizon_limit:
            passed_steps += 1
    return {
        "horizon_limit": horizon_limit,
        "passed_steps_zero_error": passed_steps,
        "actual_blowup_step": blowup_step,
    }


def demo_aperiodic_exact_orbit(steps: int) -> dict:
    t = Fraction(1, 100)
    c = (Fraction(1, 1) - t * t) / (Fraction(1, 1) + t * t)
    s = (Fraction(2, 1) * t) / (Fraction(1, 1) + t * t)
    u, v = Fraction(1, 1), Fraction(0, 1)
    max_norm_err = Fraction(0, 1)
    returned_to_start = False
    for _ in range(steps):
        u, v = c * u - s * v, s * u + c * v
        norm_err = abs(u * u + v * v - Fraction(1, 1))
        if norm_err > max_norm_err:
            max_norm_err = norm_err
        if u == Fraction(1, 1) and v == Fraction(0, 1):
            returned_to_start = True
    theta = math.acos(float(c))
    return {
        "steps": steps,
        "max_exact_norm_error": float(max_norm_err),
        "returned_to_start": returned_to_start,
        "approx_angle_rad": theta,
    }


def demo_cherry_picked_lyness_5cycle(num_seeds: int) -> dict:
    exact_passes = 0
    for k in range(1, num_seeds + 1):
        x0 = Fraction(k, k + 1)
        x1 = Fraction(k + 2, k + 3)
        seq = [x0, x1]
        for _ in range(10):
            seq.append((Fraction(1, 1) + seq[-1]) / seq[-2])
        if seq[5] == seq[0] and seq[6] == seq[1]:
            exact_passes += 1
    return {"tested_seeds": num_seeds, "exact_passes": exact_passes}


if __name__ == "__main__":
    spec_stats = audit_spec_completeness(SPEC)
    blowup = demo_delayed_blowup(horizon_limit=500, critical_m=1000)
    orbit = demo_aperiodic_exact_orbit(steps=50)
    cherry = demo_cherry_picked_lyness_5cycle(num_seeds=20)

    print("=== FORM-20200 Spec Audit Quantitative Proof ===")
    print(f"1. Missing Target & Pending Verifier: {spec_stats}")
    print(
        f"2. Tier1 vs Exact-Numeric Loophole (Delayed Blow-up): "
        f"passed {blowup['passed_steps_zero_error']}/{blowup['horizon_limit']} "
        f"exact rational steps (0 error), then blew up at step {blowup['actual_blowup_step']}"
    )
    print(
        f"3. Exact Rational Orbit Aperiodicity (Niven's theorem): "
        f"steps={orbit['steps']}, exact_norm_error={orbit['max_exact_norm_error']}, "
        f"periodic_return={orbit['returned_to_start']}, theta={orbit['approx_angle_rad']:.6f}"
    )
    print(
        f"4. Cherry-Picked Unspecified Target (Lyness 5-cycle): "
        f"{cherry['exact_passes']}/{cherry['tested_seeds']} exact rational seeds passed"
    )
