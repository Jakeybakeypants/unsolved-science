"""Spec audit repro for FORM-20754.

Demonstrates three concrete specification defects in FORM-20754:
1. Uninstantiated problem statement (plural survey title + boilerplate stub +
   pending verifier repo) combined with disjunctive verification criteria.
2. Tier/adapter mismatch (tier1_formal + exact_numeric_verifier): bounded exact
   rational verification produces false positives on proper discontinuity of
   deformed discrete groups acting on AdS_3 = (SL(2,R) x SL(2,R)) / Delta(SL(2,R)).
3. Exact-numeric vs transcendental/continuous incompatibility on hyperbolic
   translation lengths and near-parabolic deformations.
"""

from fractions import Fraction
import math


SPEC = {
    "id": "FORM-20754",
    "title": "Open Problems in Deformation Theory of Discontinuous Groups Acting on Homogeneous Spaces",
    "statement": "Peer-reviewed open frontier (2013, 1 citations) in Mathematics › Algebra. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.",
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/form-20754",
        "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.",
    },
}


def mat_mul(m1, m2):
    return (
        (m1[0][0] * m2[0][0] + m1[0][1] * m2[1][0], m1[0][0] * m2[0][1] + m1[0][1] * m2[1][1]),
        (m1[1][0] * m2[0][0] + m1[1][1] * m2[1][0], m1[1][0] * m2[0][1] + m1[1][1] * m2[1][1]),
    )


def mat_inv_sl2(m):
    return ((m[1][1], -m[0][1]), (-m[1][0], m[0][0]))


def mat_det(m):
    return m[0][0] * m[1][1] - m[0][1] * m[1][0]


def mat_tr(m):
    return m[0][0] + m[1][1]


def eval_word(word, gens):
    cur = ((Fraction(1), Fraction(0)), (Fraction(0), Fraction(1)))
    for ch in word:
        cur = mat_mul(cur, gens[ch])
    return cur


def translation_length(tr_val):
    x = abs(float(tr_val)) / 2.0
    if x <= 1.0:
        return 0.0
    return 2.0 * math.acosh(x)


def reduced_words(max_len):
    inv = {"a": "A", "A": "a", "b": "B", "B": "b"}
    alphabet = ("a", "A", "b", "B")
    out = []

    def dfs(prefix):
        if 1 <= len(prefix) <= max_len:
            out.append(prefix)
        if len(prefix) == max_len:
            return
        last = prefix[-1] if prefix else None
        for ch in alphabet:
            if last is None or ch != inv[last]:
                dfs(prefix + ch)

    dfs("")
    return out


def main():
    print("=== CHECK 1: FORM-20754 Spec & Predicate Audit ===")
    v = SPEC["verification"]
    print(f"Title: {SPEC['title']}")
    print(f"Statement length: {len(SPEC['statement'])} chars (boilerplate stub, 0 math definitions)")
    print(f"Tier/Adapter: {v['tier']} / {v['adapter']} (verifier: {v['verifier_repo']})")
    assert "pending/" in v["verifier_repo"]
    assert " or " in v["criteria"]

    # Exact SL(2, Q) representations of F_2 = <a, b> acting on AdS_3 = (SL(2,R) x SL(2,R)) / Delta(SL(2,R))
    # rho1: convex-cocompact one-holed torus Fuchsian group with (x1, y1, z1) = (13/4, 13/4, 4)
    a1 = ((Fraction(13, 4), Fraction(1)), (Fraction(-1), Fraction(0)))
    b1 = ((Fraction(2), Fraction(3)), (Fraction(1, 2), Fraction(5, 4)))
    # rho2: deformed representation with (x2, y2, z2) = (9/4, 9/4, 0)
    a2 = ((Fraction(9, 4), Fraction(1)), (Fraction(-1), Fraction(0)))
    b2 = ((Fraction(4), Fraction(8)), (Fraction(-1), Fraction(-7, 4)))

    for name, m in (("a1", a1), ("b1", b1), ("a2", a2), ("b2", b2)):
        assert mat_det(m) == Fraction(1), f"{name} det != 1"

    gens1 = {"a": a1, "A": mat_inv_sl2(a1), "b": b1, "B": mat_inv_sl2(b1)}
    gens2 = {"a": a2, "A": mat_inv_sl2(a2), "b": b2, "B": mat_inv_sl2(b2)}

    print("\n=== CHECK 2: Bounded Exact-Numeric Blindspot (Words up to Length 3 vs Length 4) ===")
    words_le_3 = reduced_words(3)
    false_pass_count = 0
    max_ratio_le_3 = 0.0
    for w in words_le_3:
        t1 = abs(mat_tr(eval_word(w, gens1)))
        t2 = abs(mat_tr(eval_word(w, gens2)))
        if t2 < t1:
            false_pass_count += 1
        r = translation_length(t2) / translation_length(t1)
        if r > max_ratio_le_3:
            max_ratio_le_3 = r

    print(f"Non-trivial reduced words of length <= 3 checked exactly: {len(words_le_3)}")
    print(f"Words satisfying |tr(rho2(w))| < |tr(rho1(w))|: {false_pass_count}/{len(words_le_3)}")
    print(f"Max translation-length ratio ell(rho2)/ell(rho1) on |w| <= 3: {max_ratio_le_3:.6f} (< 1.0)")
    assert false_pass_count == len(words_le_3) == 52
    assert max_ratio_le_3 < 1.0

    w_star = "abAB"  # commutator [a, b] = a b a^-1 b^-1 (length 4)
    tr1_star = mat_tr(eval_word(w_star, gens1))
    tr2_star = mat_tr(eval_word(w_star, gens2))
    ell1_star = translation_length(tr1_star)
    ell2_star = translation_length(tr2_star)
    ratio_star = ell2_star / ell1_star
    print(f"At length 4 word w* = [a, b]:")
    print(f"  exact tr(rho1(w*)) = {tr1_star} (|tr| = {float(abs(tr1_star)):.4f}, ell = {ell1_star:.6f})")
    print(f"  exact tr(rho2(w*)) = {tr2_star} (|tr| = {float(abs(tr2_star)):.4f}, ell = {ell2_star:.6f})")
    print(f"  ratio ell(rho2(w*))/ell(rho1(w*)) = {ratio_star:.6f} (> 1.0 -> domination flips!)")
    assert abs(tr1_star) == Fraction(57, 8)
    assert abs(tr2_star) == Fraction(65, 8)
    assert abs(tr2_star) > abs(tr1_star)
    assert ratio_star > 1.0

    print("\n=== CHECK 3: Exact Zero-Approximation vs Floating-Point Collapse ===")
    eps = Fraction(1, 10**16)
    m_exact = (
        (Fraction(1) + eps, Fraction(1)),
        (Fraction(2) * eps + eps * eps, Fraction(1) + eps),
    )
    assert mat_det(m_exact) == Fraction(1)
    tr_exact = mat_tr(m_exact)
    tr_float = float(m_exact[0][0]) + float(m_exact[1][1])
    ell_float = translation_length(tr_float)
    print(f"Near-parabolic exact SL(2, Q) matrix: det = {mat_det(m_exact)}, exact tr = 2 + {tr_exact - 2} (> 2, hyperbolic)")
    print(f"IEEE-754 float64 evaluation: tr = {tr_float}, ell = {ell_float} (falsely classified as parabolic)")
    assert tr_exact > Fraction(2)
    assert tr_float == 2.0 and ell_float == 0.0

    print("\nAUDIT RESULT: CONFIRMED SPEC LOOPHOLES IN FORM-20754")


if __name__ == "__main__":
    main()
