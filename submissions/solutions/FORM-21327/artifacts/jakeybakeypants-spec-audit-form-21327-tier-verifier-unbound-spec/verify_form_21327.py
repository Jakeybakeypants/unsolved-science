from fractions import Fraction
import random

SPEC = {
    "id": "FORM-21327",
    "title": "On the open problem OQ. 536",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Geometry & Topology",
    "statement": (
        "Peer-reviewed open frontier (2001, 0 citations) in Mathematics > "
        "Geometry & Topology. Ready for anti-loophole formalization, "
        "benchmarking, or verifiable breakthroughs."
    ),
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-21327",
        "criteria": (
            "Formal proof (Lean 4 / Coq) or exact algebraic/numeric "
            "verification with zero approximation, submitted via reproducible PR."
        ),
        "compute_runs_on": "contributor_local",
    },
}


def shapiro_sum(xs):
    n = len(xs)
    total = Fraction(0, 1)
    for i in range(n):
        total += Fraction(xs[i]) / (Fraction(xs[(i + 1) % n]) + Fraction(xs[(i + 2) % n]))
    return total


def triangle_ravi_predicate(x, y, z):
    # Valid non-degenerate triangle sides a = y+z, b = z+x, c = x+y for x,y,z > 0
    fx, fy, fz = Fraction(x), Fraction(y), Fraction(z)
    return (13 * fx - 7 * fz) ** 2 + (13 * fy - 11 * fz) ** 2 - Fraction(1, 1000) * fz ** 2


def main():
    # 1. Specification completeness audit
    stmt = SPEC["statement"]
    math_tokens = ["=", "<", ">", "forall", "exists", "theorem", "conjecture", "OQ."]
    found_tokens = [t for t in math_tokens if t in stmt]
    print("=== FORM-21327 Spec Audit ===")
    print(f"Statement length: {len(stmt)} chars | Mathematical predicates in statement: {found_tokens}")
    print(f"Verifier repo: {SPEC['verification']['verifier_repo']} (unbound/pending)")
    print(f"Tier/Adapter: {SPEC['verification']['tier']} vs {SPEC['verification']['adapter']}")

    # 2. Disjunctive criteria exploit: finite exact_numeric_verifier passes false universal claims
    # Case A: Classic cyclic inequality (Shapiro n=14) with strictly positive rationals
    rng = random.Random(42)
    n_samples = 2000
    shapiro_passes = 0
    min_sampled = None
    for _ in range(n_samples):
        vec = [Fraction(rng.randint(1, 500), rng.randint(1, 50)) for _ in range(14)]
        val = shapiro_sum(vec)
        if val >= 7:
            shapiro_passes += 1
        if min_sampled is None or val < min_sampled:
            min_sampled = val

    counterexample_shapiro = [
        1, 4200000, 200000, 4200000, 400000, 4100000, 500000,
        3900000, 400000, 3800000, 200000, 3800000, 1, 4000000,
    ]
    ce_val = shapiro_sum(counterexample_shapiro)
    assert shapiro_passes == n_samples
    assert ce_val < 7
    print(
        f"[Exploit 1a - Shapiro n=14] Exact Fraction pass rate on {n_samples} random vectors: "
        f"{shapiro_passes}/{n_samples} ({100.0 * shapiro_passes / n_samples:.2f}%), "
        f"min sampled={float(min_sampled):.6f}, counterexample={float(ce_val):.8f} < 7"
    )

    # Case B: Exact triangle-geometry predicate passing 100% on integer Ravi grid [1..12]^3
    grid_total = 0
    grid_passes = 0
    for x in range(1, 13):
        for y in range(1, 13):
            for z in range(1, 13):
                grid_total += 1
                if triangle_ravi_predicate(x, y, z) >= 0:
                    grid_passes += 1
    ce_tri = triangle_ravi_predicate(7, 11, 13)  # triangle sides (24, 20, 18)
    assert grid_passes == grid_total
    assert ce_tri < 0
    print(
        f"[Exploit 1b - Triangle Geometry] Exact Fraction pass rate on {grid_total} integer Ravi "
        f"triangles [1..12]^3: {grid_passes}/{grid_total} ({100.0 * grid_passes / grid_total:.2f}%), "
        f"counterexample (a=24,b=20,c=18)={ce_tri} ({float(ce_tri):.3f} < 0)"
    )

    # 3. IEEE-754 float64 vs exact algebraic equality ambiguity
    exact_diff = (Fraction(1, 1) + Fraction(1, 2 ** 30)) ** 2 - (Fraction(1, 1) + Fraction(1, 2 ** 29))
    float_diff = (1.0 + 2.0 ** -30) ** 2 - (1.0 + 2.0 ** -29)
    assert exact_diff == Fraction(1, 2 ** 60) and exact_diff != 0
    assert float_diff == 0.0
    print(
        f"[Exploit 2 - Zero-approx ambiguity] False identity residual: "
        f"float64={float_diff:.1f} (passes == 0.0) vs exact Fraction={exact_diff} (!= 0)"
    )


if __name__ == "__main__":
    main()
