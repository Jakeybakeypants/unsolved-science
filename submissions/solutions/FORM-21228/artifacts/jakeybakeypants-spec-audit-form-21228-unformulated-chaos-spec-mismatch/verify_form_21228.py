import math
import random
from fractions import Fraction

SPEC = {
    "id": "FORM-21228",
    "title": "Some open problems in chaos theory and dynamics 10000 open problems",
    "statement": "Peer-reviewed open frontier (2010, 0 citations) in Mathematics > Dynamical Systems. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "tier": "tier1_formal",
    "adapter": "exact_numeric_verifier",
    "verifier_repo": "verifiers/pending/form-21228",
    "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
    "compute_runs_on": "contributor_local",
}


def audit_spec_structure() -> None:
    stmt = SPEC["statement"]
    has_equation = any(ch in stmt for ch in ("=", "<", ">", "+", "*"))
    is_compendium = "10000 open problems" in SPEC["title"].lower()
    tier_adapter_mismatch = (
        SPEC["tier"] == "tier1_formal" and SPEC["adapter"] == "exact_numeric_verifier"
    )
    verifier_missing = "pending/" in SPEC["verifier_repo"]
    disjunctive_bypass = " or " in SPEC["criteria"].lower()
    print("[1] Spec Structure Audit (FORM-21228)")
    print(f"  statement_chars={len(stmt)}, contains_math_expr={has_equation}")
    print(f"  multi_problem_compendium_title={is_compendium}")
    print(f"  tier_adapter_mismatch={tier_adapter_mismatch} ({SPEC['tier']} vs {SPEC['adapter']})")
    print(f"  verifier_pending={verifier_missing} ({SPEC['verifier_repo']})")
    print(f"  disjunctive_criteria_bypass={disjunctive_bypass}, compute={SPEC['compute_runs_on']}")


def demo_float64_exact_collapse() -> None:
    # Doubling map T(x) = 2x mod 1 is exact in IEEE-754 binary64 (zero rounding error).
    rng = random.Random(42)
    n_trials = 1000
    max_steps = 200
    collapse_steps = []
    for _ in range(n_trials):
        x = rng.random()
        steps = 0
        while x != 0.0 and steps < max_steps:
            x = 2.0 * x
            if x >= 1.0:
                x -= 1.0
            steps += 1
        if x == 0.0:
            collapse_steps.append(steps)

    exact_frac = Fraction(1, 10)
    frac_orbit = []
    for _ in range(6):
        exact_frac = (2 * exact_frac) % 1
        frac_orbit.append(str(exact_frac))

    print("\n[2] IEEE-754 Exact-Arithmetic Collapse on Chaotic Doubling Map T(x) = 2x mod 1")
    print(f"  collapsed_to_zero={len(collapse_steps)}/{n_trials} ({100.0 * len(collapse_steps) / n_trials:.1f}%)")
    print(f"  steps_to_collapse: min={min(collapse_steps)}, max={max(collapse_steps)}, mean={sum(collapse_steps) / len(collapse_steps):.2f}")
    print(f"  exact_rational_orbit_from_1_10={frac_orbit} (never hits 0)")
    print(f"  true_lyapunov_exponent=ln(2)={math.log(2.0):.6f} > 0, float64_empirical_limit=0 (fixed point)")


def demo_exact_rational_blowup() -> None:
    # Logistic map f_4(x) = 4x(1 - x) from rational x_0 = 1/5 has denominator 5^(2^n).
    x = Fraction(1, 5)
    print("\n[3] Exact Rational Bit-Length Blowup on Logistic Map f_4(x) = 4x(1 - x), x_0 = 1/5")
    for n in range(1, 15):
        x = 4 * x * (1 - x)
        bits = x.denominator.bit_length()
        approx_digits = math.floor(bits * math.log10(2.0)) + 1
        if n in (1, 5, 10, 14):
            print(f"  step={n:2d}: denominator_bits={bits:6d}, approx_decimal_digits={approx_digits:5d}")


def demo_cherry_picked_orbit_gaming() -> None:
    # Choosing x_0 = 1/4 under f_4(x) = 4x(1 - x) reaches unstable fixed point 3/4 in 1 step.
    x = Fraction(1, 4)
    orbit = []
    for _ in range(1000):
        x = 4 * x * (1 - x)
        orbit.append(x)
    all_fixed = all(v == Fraction(3, 4) for v in orbit)
    deriv_abs = abs(4 * (1 - 2 * Fraction(3, 4)))
    print("\n[4] Exact-Verifier Orbit Cherry-Picking on Globally Chaotic f_4(x) = 4x(1 - x)")
    print(f"  x_0=1/4 -> x_1..x_1000 identically equal to 3/4: {all_fixed} (zero numerical error)")
    print(f"  local_multiplier=|f_4'(3/4)|={deriv_abs} (unstable fixed point, ln|f'|={math.log(float(deriv_abs)):.6f})")


if __name__ == "__main__":
    audit_spec_structure()
    demo_float64_exact_collapse()
    demo_exact_rational_blowup()
    demo_cherry_picked_orbit_gaming()
