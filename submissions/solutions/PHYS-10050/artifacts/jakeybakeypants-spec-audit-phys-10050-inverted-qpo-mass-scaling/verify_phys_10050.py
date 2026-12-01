import math

# IAU nominal solar mass parameter (m^3 / s^2) and speed of light (m / s)
G_M_SUN = 1.3271244e20
C = 299792458.0

t_g_sun = G_M_SUN / (C ** 3)
r_g_sun = G_M_SUN / (C ** 2)

# Schwarzschild ISCO orbital period: P_ISCO = 2*pi*6^(3/2) * (GM / c^3)
K_ISCO = 2.0 * math.pi * (6.0 ** 1.5)

def p_isco_seconds(mass_solar: float) -> float:
    return K_ISCO * t_g_sun * mass_solar

def r_g_meters(mass_solar: float) -> float:
    return r_g_sun * mass_solar

# Anchor stated inverse-mass period law P_stated(M) = P_0 * (M_0 / M) at M_0 = 10 M_sun
M0 = 10.0
P0 = p_isco_seconds(M0)

def p_stated_seconds(mass_solar: float) -> float:
    return P0 * (M0 / mass_solar)

# Critical mass above which c * P_stated < r_g (light-crossing causality violation)
m_crit_solar = M0 * math.sqrt(K_ISCO)

print("=== PHYS-10050 Spec Audit: Inverted QPO Period-Mass Scaling ===")
print(f"Anchor: M0 = {M0:.1f} M_sun, P_ISCO(M0) = {P0:.6e} s ({1.0/P0:.2f} Hz)")
print(f"Causality threshold for stated P ~ 1/M law: M_crit = {m_crit_solar:.2f} M_sun\n")
print(f"{'Mass (M_sun)':>12} | {'P_ISCO ~ M (s)':>14} | {'P_stated ~ 1/M (s)':>18} | {'P_ISCO / P_stated':>17} | {'c * P_stated / r_g':>18}")
print("-" * 90)
for m in [10.0, 100.0, 1.0e3, 4.0e6, 1.0e8]:
    p_phys = p_isco_seconds(m)
    p_spec = p_stated_seconds(m)
    ratio = p_phys / p_spec
    causality = (C * p_spec) / r_g_meters(m)
    print(f"{m:12.1e} | {p_phys:14.4e} | {p_spec:18.4e} | {ratio:17.4e} | {causality:18.4e}")

# Demonstrate exact_numeric_verifier reward-hacking / unsatisfiability
observed_qpo_ratios = {
    "GRO J1655-40 (BH)": 450.0 / 300.0,
    "XTE J1550-564 (BH)": 276.0 / 184.0,
    "GRS 1915+105 (BH)": 67.0 / 41.0,
    "Sco X-1 (NS)": 1100.0 / 800.0,
}
target_3_2 = 1.5
print("\n=== Exact-Verifier (zero approximation) vs Astrophysical QPO Ratios ===")
for src, ratio in observed_qpo_ratios.items():
    rel_err = abs(ratio - target_3_2) / target_3_2
    print(f"{src:20s}: ratio = {ratio:.4f}, rel_err from 3:2 = {rel_err:.4%}, exact_zero_approx_pass = {rel_err == 0.0}")

# A trivial unphysical identity passes exact algebraic equality against the flawed statement
dummy_residual = abs(p_stated_seconds(1.0e8) - P0 * (M0 / 1.0e8))
print(f"\nTrivial unphysical P~1/M formula residual at 1e8 M_sun: {dummy_residual:.1e} (passes zero-approx check despite 1e14x error)")
