from fractions import Fraction
import math

# --- PHYS-10081 statement as published in the catalog ---
statement = "Explain the discrepancy between the experimental and theoretical determinations of the heat capacity critical exponent ."

print("== 1. Statement defect: the exponent symbol is missing ==")
print("Statement tail:", repr(statement[-30:]))
print("Contains 'exponent .' (symbol dropped):", "exponent ." in statement)
print("Any Greek letter present:", any('\u03b1' <= c <= '\u03c9' for c in statement))

# --- Literature numbers the discrepancy is implicitly about ---
# Experiment: Lipa et al. 2003 (Space Shuttle, lambda point): alpha = -0.0127 +/- 0.0003
# Theory: Campostrini et al. 2006 nu = 0.6717(1); bootstrap (Chester et al. 2020) nu = 0.67175(10)
# Hyperscaling (d=3): alpha = 2 - 3 nu
a_exp, s_exp = -0.0127, 0.0003
print("\n== 2. The discrepancy is a statistical one with no stated criterion ==")
for name, nu, snu in [("MC+HT 2006", 0.6717, 0.0001), ("bootstrap 2020", 0.67175, 0.00010)]:
    a_th = 2 - 3 * nu
    s_th = 3 * snu
    z = abs(a_th - a_exp) / math.hypot(s_th, s_exp)
    print(f"{name}: alpha_th={a_th:+.5f}+/-{s_th:.5f}  alpha_exp={a_exp:+.4f}+/-{s_exp}  diff={a_th-a_exp:+.5f}  z={z:.1f} sigma")
print("Spec gives no tolerance, no sigma threshold, and no 'which data set' rule.")
for k in (3, 5, 6, 8):
    print(f"  if tolerance = {k} sigma -> 'discrepancy' {'exists' if 5.7 > k else 'vanishes'}")

# --- Exact-arithmetic verifier gaming ---
print("\n== 3. 'Exact, zero-approximation' check is trivially satisfiable ==")
alpha_exp_exact = Fraction(-127, 10000)   # Lipa central value as a rational
nu_fake = (2 - alpha_exp_exact) / 3        # chosen so hyperscaling gives alpha_exp exactly
alpha_from_fake = 2 - 3 * nu_fake
print("Fake nu (rational):", nu_fake, "=", float(nu_fake))
print("alpha = 2-3nu exactly equals experiment:", alpha_from_fake == alpha_exp_exact)

nu_th_exact = Fraction(6717, 10000)
alpha_th_exact = 2 - 3 * nu_th_exact
print("Theory nu=6717/10000 -> alpha =", alpha_th_exact, "=", float(alpha_th_exact))
print("alpha_th == alpha_exp exactly?", alpha_th_exact == alpha_exp_exact)
print("Fake nu is off from theory nu by", float(nu_fake - nu_th_exact),
      "=", float(nu_fake - nu_th_exact) / 1e-4, "x theory sigma(nu)")
print("Both a 'matches experiment' and a 'matches theory' rational pass an exact-equality check,")
print("so exact_numeric_verifier cannot distinguish an explanation from numerology;")
print("real exponents are irrational/unknown, so 'zero approximation' is unattainable or vacuous.")
