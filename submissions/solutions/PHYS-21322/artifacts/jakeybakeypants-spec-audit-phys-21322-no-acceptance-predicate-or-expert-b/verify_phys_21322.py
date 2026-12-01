import math
import random

# Verification block for PHYS-21322, copied verbatim from the spec
CRITERIA = ("Two-stage validation: reproducible in-silico / analytical screening "
            "followed by experimental lab confirmation or expert review.")
TIER = "tier3_hybrid_lab"
ADAPTER = "protocol_peer_review"
VERIFIER_REPO = "verifiers/pending/phys-21322"

print("=== 1. Static audit of the criteria text ===")
n_digits = sum(ch.isdigit() for ch in CRITERIA)
print("numeric characters in criteria (tolerance, precision, N, threshold):", n_digits)
print("contains disjunction ' or ' in stage 2:", " or " in CRITERIA)
print("names a target isotope system, element, or observable:",
      any(k in CRITERIA.lower() for k in ["hf", "lu", "sm", "nd", "w", "u-pb", "isotope", "delta", "epsilon"]))
print("verifier_repo is still pending:", "pending" in VERIFIER_REPO)

# Literal executable reading of the criteria: stage 1 AND (lab OR expert)
def accept(sub):
    stage1 = sub["script_is_reproducible"]          # 'reproducible in-silico screening'
    stage2 = sub["lab_confirmation"] or sub["expert_review_claimed"]
    return bool(stage1 and stage2)

print()
print("=== 2. Trivial constant 'screening' passes the literal predicate ===")
def trivial_screen(seed=0):
    rng = random.Random(seed)
    _ = rng.random()
    return 4.567  # hard-coded 'age' in Ga, no data analysed
rerun_equal = trivial_screen(0) == trivial_screen(0)
sub = {"script_is_reproducible": rerun_equal,
       "lab_confirmation": False,
       "expert_review_claimed": True}
print("hard-coded constant, no lab data, self-claimed expert review ->", accept(sub))

print()
print("=== 3. Same data, two defensible decay constants, no spec to choose ===")
# 176Lu decay constants in the literature (per yr): 1.867e-11 (Soderlund 2004) vs 1.983e-11 (Bizzarro 2003)
lam_a = 1.867e-11
lam_b = 1.983e-11
t_true = 4.567e9
slope = math.exp(lam_a * t_true) - 1.0  # 176Hf/177Hf vs 176Lu/177Hf isochron slope
age_a = math.log(1 + slope) / lam_a
age_b = math.log(1 + slope) / lam_b
print("isochron slope: %.5f" % slope)
print("age with lambda_a: %.1f Myr" % (age_a / 1e6))
print("age with lambda_b: %.1f Myr" % (age_b / 1e6))
diff = abs(age_a - age_b) / 1e6
print("discrepancy from decay-constant choice alone: %.1f Myr (%.2f%%)" % (diff, 100 * diff / (age_a / 1e6)))

# Both mutually inconsistent claims are accepted, since nothing fixes a numeric target or tolerance
subA = {"script_is_reproducible": True, "lab_confirmation": False, "expert_review_claimed": True}
subB = dict(subA)
print("claim A (%.0f Myr) accepted: %s" % (age_a / 1e6, accept(subA)))
print("claim B (%.0f Myr) accepted: %s" % (age_b / 1e6, accept(subB)))

print()
print("=== 4. Verdict ===")
assert n_digits == 0
assert accept(sub) is True
assert diff > 100
print("CONFIRMED: no quantitative acceptance predicate; stage 2 bypassed via 'or expert review';")
print("a constant-output script plus a self-asserted review passes; contradictory results (>100 Myr apart) both pass.")
