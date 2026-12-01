import json
import math
from fractions import Fraction

SPEC = {
    "id": "FORM-20816",
    "title": "Some open problems of geometric origin",
    "domain": "Formal Sciences",
    "field": "Mathematics",
    "subfield": "Geometry & Topology",
    "statement": "Peer-reviewed open frontier (2026, 0 citations) in Mathematics \u203a Geometry & Topology. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-20816",
        "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
    },
    "sources": [{"url": "https://doi.org/10.4171/ggd/1020"}],
}


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


def min_rational_approx_error(target: float, max_den: int = 10000) -> tuple[Fraction, float]:
    best_frac = Fraction(round(target), 1)
    best_err = abs(target - float(best_frac))
    x = target
    p0, q0 = 0, 1
    p1, q1 = 1, 0
    for _ in range(40):
        a = math.floor(x)
        p2 = a * p1 + p0
        q2 = a * q1 + q0
        if q2 > max_den:
            break
        frac = Fraction(p2, q2)
        err = abs(target - float(frac))
        if err < best_err:
            best_err = err
            best_frac = frac
        rem = x - a
        if rem <= 1e-15:
            break
        x = 1.0 / rem
        p0, q0 = p1, q1
        p1, q1 = p2, q2
    return best_frac, best_err


def main() -> None:
    stmt = SPEC["statement"]
    verif = SPEC["verification"]
    words = stmt.split()
    has_quantifier = any(tok in stmt.lower() for tok in ("for all", "there exists", "prove", "theorem", "conjecture"))
    is_pending_verifier = "pending" in verif["verifier_repo"]
    disjunctive_bypass = (verif["tier"] == "tier1_formal") and ("or exact algebraic/numeric" in verif["criteria"])
    adapter_mismatch = (verif["tier"] == "tier1_formal") and (verif["adapter"] == "exact_numeric_verifier")

    print("=== FORM-20816 Spec Audit ===")
    print(f"Statement length: {len(stmt)} chars, {len(words)} words, mathematical_quantifiers={has_quantifier}")
    print(f"Verifier repo unimplemented: {is_pending_verifier} ({verif['verifier_repo']})")
    print(f"Tier/Adapter mismatch: {adapter_mismatch} (tier={verif['tier']}, adapter={verif['adapter']})")
    print(f"Formal proof bypass via disjunction: {disjunctive_bypass}")

    # 1. Soundness gap: finite exact verification passes 100% on false universal geometric claims
    moser_bounded = [Fraction(1 + math.comb(n, 2) + math.comb(n, 4)) - Fraction(2 ** (n - 1)) for n in range(1, 6)]
    moser_n6_err = Fraction(1 + math.comb(6, 2) + math.comb(6, 4)) - Fraction(2 ** 5)
    print(
        f"Moser circle partition exact check n=1 to 5: "
        f"{sum(e == 0 for e in moser_bounded)}/{len(moser_bounded)} pass (max_err={max(abs(e) for e in moser_bounded)}), "
        f"n=6 counterexample err={moser_n6_err}"
    )

    fermat_bounded = [is_prime(2 ** (2 ** k) + 1) for k in range(5)]
    fermat_k5 = 2 ** 32 + 1
    print(
        f"Fermat constructible polygon prime check k=0 to 4: "
        f"{sum(fermat_bounded)}/{len(fermat_bounded)} pass, "
        f"k=5 counterexample {fermat_k5} == 641 * {fermat_k5 // 641} (prime={is_prime(fermat_k5)})"
    )

    # 2. Transcendental geometric invariants cannot satisfy zero-approximation rational checks
    pi_frac, pi_err = min_rational_approx_error(math.pi, max_den=10000)
    dehn_ratio = math.acos(1.0 / 3.0) / math.pi
    dehn_frac, dehn_err = min_rational_approx_error(dehn_ratio, max_den=10000)
    print(f"Best rational approx q<=10000 for pi: {pi_frac}, nonzero_err={pi_err:.3e}")
    print(f"Best rational approx q<=10000 for acos(1/3)/pi: {dehn_frac}, nonzero_err={dehn_err:.3e}")

    # 3. Unpinned target allows trivial self-selected exact identity to pass criteria
    platonic = [("tetrahedron", 4, 6, 4), ("cube", 8, 12, 6), ("octahedron", 6, 12, 8), ("dodecahedron", 20, 30, 12), ("icosahedron", 12, 30, 20)]
    euler_errs = [Fraction(v - e + f) - Fraction(2) for _, v, e, f in platonic]
    print(
        f"Self-selected trivial geometry identity (Euler V-E+F=2 on 5 Platonic solids): "
        f"{sum(e == 0 for e in euler_errs)}/{len(euler_errs)} exact pass, max_err={max(abs(e) for e in euler_errs)}"
    )

    assert not has_quantifier and is_pending_verifier and adapter_mismatch and disjunctive_bypass
    assert all(e == 0 for e in moser_bounded) and moser_n6_err == -1
    assert all(fermat_bounded) and not is_prime(fermat_k5)
    assert pi_err > 1e-8 and dehn_err > 1e-10
    assert all(e == 0 for e in euler_errs)
    print("VERIFIED: FORM-20816 spec admits unpinned problem selection and tier1_formal exact-numeric soundness bypass.")


if __name__ == "__main__":
    main()
