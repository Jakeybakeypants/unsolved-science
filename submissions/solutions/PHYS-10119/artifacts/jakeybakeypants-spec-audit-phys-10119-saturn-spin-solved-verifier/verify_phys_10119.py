import math

SPEC = {
    "id": "PHYS-10119",
    "title": "A discrepancy in measurements of Saturn's core spin between Voyager 2 and Cassini\u2013Huygens data was...",
    "status": "open",
    "impact_rank": "nobel",
    "statement": "A discrepancy in measurements of Saturn's core spin between Voyager 2 and Cassini\u2013Huygens data was resolved in 2015 with determination from its gravitational field.",
    "verification": {
        "tier": "tier1_formal",
        "adapter": "exact_numeric_verifier",
        "verifier_repo": "verifiers/pending/phys-10119",
        "criteria": "Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR."
    }
}

# Audit 1: Catalog ingestion & status contradiction checks
title_truncated = SPEC["title"].endswith("...")
resolved_phrase = "resolved in 2015" in SPEC["statement"].lower()
has_question_or_target = "?" in SPEC["statement"] or any(ch.isdigit() and ch not in "2015" for ch in SPEC["statement"].replace("Voyager 2", ""))

print("=== PHYS-10119 Specification Audit ===")
print(f"Title truncated mid-sentence: {title_truncated} (len={len(SPEC['title'])})")
print(f"Status='{SPEC['status']}', impact_rank='{SPEC['impact_rank']}', yet statement says 'resolved in 2015': {resolved_phrase}")
print(f"Contains explicit problem question or target observable: {has_question_or_target}")
print(f"Verifier repo status: {SPEC['verification']['verifier_repo']} (adapter={SPEC['verification']['adapter']})")

# Audit 2: Quantitative proof that 'exact_numeric_verifier' with zero approximation
# is physically ill-posed for Saturn's gravitational core-spin inverse problem.
GM_SATURN = 3.79312077e16   # m^3 / s^2 (Cassini gravity)
R_EQ = 60268000.0           # m (1-bar equatorial radius)
R_POL = 54364000.0          # m (1-bar polar radius)
J2 = 0.01629071             # zonal gravity harmonic J2

# Historical measurements & 2015 gravity+oblateness resolution (Helled et al. 2015, Nature 520)
T_VOYAGER_SKR = 10 * 3600 + 39 * 60 + 22.4   # 38362.4 s
T_CASSINI_SKR = 10 * 3600 + 47 * 60 + 6.0    # 38826.0 s
T_HELLED_2015 = 10 * 3600 + 32 * 60 + 45.0   # 37965.0 s
SIGMA_HELLED = 46.0                          # +/- 46 s empirical/model uncertainty

# First-order Clairaut hydrostatic approximation: f ~ (3/2)*J2 + (1/2)*q => q ~ 2*f - 3*J2
flattening = (R_EQ - R_POL) / R_EQ
q_first_order = 2.0 * flattening - 3.0 * J2
omega_first_order = math.sqrt(q_first_order * GM_SATURN / (R_EQ ** 3))
T_first_order = 2.0 * math.pi / omega_first_order

skr_discrepancy_s = abs(T_CASSINI_SKR - T_VOYAGER_SKR)
clairaut_model_error_s = abs(T_first_order - T_HELLED_2015)
clairaut_rel_error_pct = 100.0 * clairaut_model_error_s / T_HELLED_2015
helled_rel_uncertainty_pct = 100.0 * SIGMA_HELLED / T_HELLED_2015

print("\n=== Physical Verification Mismatch (Gravity Inversion) ===")
print(f"Voyager 2 vs Cassini SKR discrepancy: {skr_discrepancy_s:.1f} s ({100.0*skr_discrepancy_s/T_VOYAGER_SKR:.2f}%)")
print(f"Helled et al. (2015) gravity+oblateness period: {T_HELLED_2015:.1f} +/- {SIGMA_HELLED:.1f} s (rel. uncertainty = {helled_rel_uncertainty_pct:.3f}%)")
print(f"First-order Clairaut exact algebraic estimate: {T_first_order:.1f} s (model truncation error = {clairaut_model_error_s:.1f} s / {clairaut_rel_error_pct:.2f}%)")
print(f"Zero-approximation exact check compatibility: IMPOSSIBLE (empirical uncertainty {SIGMA_HELLED:.0f} s > 0, 1st-order error = {clairaut_model_error_s/SIGMA_HELLED:.1f} sigma)")

assert title_truncated and resolved_phrase and SPEC["status"] == "open"
assert SIGMA_HELLED > 0 and clairaut_model_error_s > 10 * SIGMA_HELLED
