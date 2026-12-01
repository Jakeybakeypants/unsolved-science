from fractions import Fraction

def integrate_monomial_on_unit(coeff: Fraction, power: int) -> Fraction:
    return coeff / Fraction(power + 1, 1)

def eval_qi_gap_monomial(coeff: Fraction, power: int, exp_p: int = 3, exp_q: int = 2) -> tuple[Fraction, Fraction, Fraction]:
    lhs = integrate_monomial_on_unit(coeff ** exp_p, exp_p * power)
    base = integrate_monomial_on_unit(coeff, power)
    rhs = base ** exp_q
    return lhs, rhs, lhs - rhs

def main() -> None:
    print("=== FORM-20668 Spec Audit Repro (Pure Stdlib Exact Rational Arithmetic) ===")
    print("1. Missing Statement / Unidentifiable Inequality:")
    print("   Catalog statement omits the inequality, domain [a, b], exponents, and derivative/boundary hypotheses.")
    print("")
    print("2. Exact Numeric Verification Loophole (Unsound for tier1_formal functional inequalities):")
    passed = 0
    total = 100
    min_gap = None
    for k in range(total):
        coeff = Fraction(k + 1, 1)
        lhs, rhs, gap = eval_qi_gap_monomial(coeff, k)
        if gap >= 0:
            passed += 1
        if min_gap is None or gap < min_gap:
            min_gap = gap
    print(f"   Exact rational check on {total} smooth polynomials f_k(x) = (k+1)x^k on [0, 1]: {passed}/{total} passed (min gap = {min_gap})")
    print("")
    print("3. Counterexample when hypotheses are omitted / unstated:")
    lhs_tight, rhs_tight, gap_tight = eval_qi_gap_monomial(Fraction(1, 1), 1)
    lhs_fail, rhs_fail, gap_fail = eval_qi_gap_monomial(Fraction(1, 2), 1)
    print(f"   h(x) = x (satisfies h'(x) >= 1): LHS = {lhs_tight}, RHS = {rhs_tight}, gap = {gap_tight}")
    print(f"   g(x) = x/2 (smooth, nonnegative, g(0)=0, violates unstated h'>=1): LHS = {lhs_fail}, RHS = {rhs_fail}, gap = {gap_fail}")
    assert passed == total
    assert gap_fail < 0
    print("   Result: exact_numeric_verifier passes 100% on selected rational test cases while failing universal formal soundness.")

if __name__ == "__main__":
    main()
