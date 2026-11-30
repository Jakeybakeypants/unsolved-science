import math, time
start = time.time()

# Demonstrate BIO-10018 Loophole 2: Endpoint RMSD/TM-score is blind to folding kinetics k_f
# Two proteins with identical native structure (RMSD = 0.0 A, TM-score = 1.0)
# but barrier heights dG_ddagger = 2.0 kcal/mol (fast folder) vs 10.5 kcal/mol (slow folder)
RT = 0.593  # kcal/mol at 298 K
k0 = 1e6    # s^-1 prefactor

kf_fast = k0 * math.exp(-2.0 / RT)
kf_slow = k0 * math.exp(-10.5 / RT)
ratio = kf_fast / kf_slow

rmsd_fast, rmsd_slow = 0.0, 0.0
assert rmsd_fast == rmsd_slow == 0.0
assert ratio > 1e6
assert time.time() - start < 30
print(f'BIO-10018 check PASS: identical endpoint RMSD=0.0 A, yet k_f differs by {ratio:.2e}x ({kf_fast:.1f} vs {kf_slow:.3e} s^-1)')
