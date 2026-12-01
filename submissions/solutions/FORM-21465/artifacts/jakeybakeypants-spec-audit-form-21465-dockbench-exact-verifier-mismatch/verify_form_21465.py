import math
from fractions import Fraction

# FORM-21465: DockBench / D3R GC2015 docking-selector paper (empirical molecular docking)
# is paired with tier1_formal + exact_numeric_verifier ('zero approximation').
# Pure-stdlib demonstration of three concrete defects.

print('=== 1. Exact/zero-approximation check is ill-defined for float RMSD statistics ===')
a = [1e16, 1.0, -1e16]
b = [1e16, -1e16, 1.0]
print('sum(a) =', sum(a), ' sum(b) =', sum(b), ' (same multiset, different order)')
print('fsum(a) =', math.fsum(a), ' fsum(b) =', math.fsum(b))
print('sum([0.1]*10) == 1.0 ?', sum([0.1] * 10) == 1.0, ' fsum ==1.0 ?', math.fsum([0.1] * 10) == 1.0)
order_dependent = sum(a) != sum(b)
print('Identical data yields different exact-equality outcomes by summation order:', order_dependent)

print()
print('=== 2. Spec names no observable/threshold: ranking of programs flips ===')
A = [1.9] * 10
B = [0.5] * 5 + [2.1] * 5

def success(r, t=2.0):
    return Fraction(sum(1 for x in r if x < t), len(r))

def mean(r):
    return math.fsum(r) / len(r)

print('Program A: success@2A =', float(success(A)), ' mean RMSD =', mean(A))
print('Program B: success@2A =', float(success(B)), ' mean RMSD =', mean(B))
best_success = 'A' if success(A) > success(B) else 'B'
best_mean = 'A' if mean(A) < mean(B) else 'B'
print('Best by success rate:', best_success, '| best by mean RMSD:', best_mean)
flip = best_success != best_mean
print('Winner depends on unspecified metric:', flip)

print()
print('=== 3. No ban on ground-truth leakage: oracle selector scores 100% exactly ===')
# 3 docking programs, 6 ligands; each program succeeds (RMSD 1.0) on a different pair.
rm = [
    [1.0, 1.0, 5.0, 5.0, 5.0, 5.0],
    [5.0, 5.0, 1.0, 1.0, 5.0, 5.0],
    [5.0, 5.0, 5.0, 5.0, 1.0, 1.0],
]
n = len(rm[0])
best_single = max(success(row) for row in rm)
# oracle picks, per ligand, the program with min RMSD to the crystal pose (needs the answer)
oracle_pick = [min(range(3), key=lambda p: rm[p][j]) for j in range(n)]
oracle_rmsd = [rm[oracle_pick[j]][j] for j in range(n)]
oracle = success(oracle_rmsd)
print('Best honest single program success =', best_single, '=', float(best_single))
print('Oracle (uses crystal-pose RMSD) success =', oracle, '=', float(oracle))
print('Exact Fraction check oracle == 1:', oracle == 1)
leak = oracle == 1 and best_single < 1
print('Exact verifier cannot distinguish a leaking selector from a real one:', leak)

print()
ok = order_dependent and flip and leak
print('ALL DEFECTS DEMONSTRATED:', ok)
