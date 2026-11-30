import math
from fractions import Fraction

# PHYS-10067 spec audit: the statement bundles 7 questions and the verifier requires
# 'exact ... verification with zero approximation'. The only question with a numeric
# answer ('heaviest possible chemical element') has NO model-independent exact value.
# Several textbook models each give a different exact integer, all of which would pass
# an exact_numeric_verifier that has no fixed ground-truth target.

statement = ("What is the nature of the nuclear force that binds protons and neutrons into stable nuclei and rare isotopes? "
 "What is the explanation for the EMC effect? "
 "What is the nature of exotic excitations in nuclei at the frontiers of stability and their role in stellar processes? "
 "What is the nature of neutron stars and dense nuclear matter? "
 "What is the origin of the elements in the cosmos? "
 "What are the nuclear reactions that drive stars and stellar explosions? "
 "What is the heaviest possible chemical element?")
nq = statement.count('?')
print(f"[1] Distinct questions bundled in ONE problem id: {nq}")
print("    Only 1 of them (heaviest element) is even a numeric target; 6 are qualitative 'what is the nature of...'.")

# CODATA 2022 inverse fine-structure constant 137.035999177(21)
ainv = Fraction(137035999177, 10**9)
unc = Fraction(21, 10**9)
alpha = 1 / float(ainv)

def zmax_dirac_point(kappa):
    # gamma = sqrt(kappa^2 - (Z a)^2) real  <=>  Z < |kappa|/alpha ; largest integer Z (strict)
    x = abs(kappa) * ainv
    z = int(x)
    return z if z < x else z - 1

z_dirac_1s = zmax_dirac_point(1)
# Klein-Gordon (spin-0) l=0: sqrt(1/4 - (Z a)^2) real <=> Z < 1/(2 alpha)
x = ainv / 2
z_kg = int(x)
z_kg = z_kg if z_kg < x else z_kg - 1

# robustness to alpha uncertainty (exact rational arithmetic)
lo = int(ainv - unc); hi = int(ainv + unc)
print(f"[2] Dirac point-nucleus 1s limit: Z_max = {z_dirac_1s} (floor(1/alpha) is the same for 1/alpha in [{float(ainv-unc):.9f},{float(ainv+unc):.9f}]: {lo==hi})")
for Z in (136, 137, 138):
    arg = 1 - (Z * alpha) ** 2
    e = math.sqrt(arg) if arg > 0 else float('nan')
    print(f"    Z={Z}: E_1s/mc^2 = {e:.6f}  ({'real' if arg>0 else 'COMPLEX -> no bound state in this model'})")

print(f"[3] Klein-Gordon (spin-0) point-nucleus limit: Z_max = {z_kg}")
print(f"[4] Dirac j=3/2 (kappa=2) point-nucleus limit: Z_max = {zmax_dirac_point(2)}")
print("[5] Experimentally synthesized heaviest element: Z = 118 (Og)")
print("[6] Literature (cited, not computed here): finite-size-nucleus Dirac 1s dives into the negative continuum near Z~172-173")

answers = {"experimental": 118, "KG_point": z_kg, "Dirac_point_1s": z_dirac_1s, "Dirac_point_kappa2": zmax_dirac_point(2), "Dirac_finite_nucleus(lit)": 173}
print("\nCandidate 'exact, zero-approximation' answers to 'heaviest possible element':")
for k, v in answers.items():
    print(f"   {k:28s} -> Z = {v}")
print(f"Distinct exact answers: {len(set(answers.values()))}; spec defines no model, no stability/lifetime criterion, no ground truth.")
assert len(set(answers.values())) == 5
assert z_dirac_1s == 137 and z_kg == 68
print("LOOPHOLE CONFIRMED: an exact_numeric_verifier cannot adjudicate; any model-dependent integer is 'exact', and a Z=137 submission passes by trivially re-deriving floor(1/alpha) without addressing any of the 7 questions.")
