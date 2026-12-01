import math

# FORM-21494 audit: D3R GC3 shape-similarity pose prediction is an empirical,
# RMSD-threshold docking task, yet it is filed as tier1_formal / exact_numeric_verifier
# ('zero approximation'). Stdlib only.

def build_ligand():
    atoms = []  # (element, x, y, z)
    for k in range(6):
        a = math.radians(60 * k)
        atoms.append(('C', 1.4 * math.cos(a), 1.4 * math.sin(a), 0.0))
    for k in (1, 2, 4, 5):
        a = math.radians(60 * k)
        atoms.append(('H', 2.5 * math.cos(a), 2.5 * math.sin(a), 0.0))
    atoms.append(('X', 2.9, 0.0, 0.0))
    atoms.append(('Y', -2.9, 0.0, 0.0))
    return atoms

def rmsd(A, B, perm=None):
    n = len(A)
    perm = perm or list(range(n))
    s = 0.0
    for i in range(n):
        a = A[i]
        b = B[perm[i]]
        assert a[0] == b[0]
        s += (a[1]-b[1])**2 + (a[2]-b[2])**2 + (a[3]-b[3])**2
    return math.sqrt(s / n)

ref = build_ligand()
# Atom order: C0..C5, H1,H2,H4,H5 (idx 6..9), X(10), Y(11)
# 180-degree flip of the para-substituted ring about the X-Y axis (y->-y, z->-z):
# physically the identical molecule in the identical pocket pose.
flipped = [(e, x, -y, -z) for (e, x, y, z) in ref]

THRESH = 2.0  # standard 'successful pose' cutoff in Angstrom
naive = rmsd(flipped, ref)
# Graph automorphism of the ring: C1<->C5, C2<->C4, H1<->H5, H2<->H4
perm = list(range(12))
perm[1], perm[5] = 5, 1
perm[2], perm[4] = 4, 2
perm[6], perm[9] = 9, 6
perm[7], perm[8] = 8, 7
sym = rmsd(flipped, ref, perm)

print('A) Same physical pose, two RMSD conventions')
print('   naive index-ordered RMSD   = %.4f A -> %s' % (naive, 'PASS' if naive <= THRESH else 'FAIL'))
print('   symmetry-corrected RMSD    = %.4f A -> %s' % (sym, 'PASS' if sym <= THRESH else 'FAIL'))
assert naive > THRESH and sym < 1e-12

# B) 'zero approximation' exact check vs. real data precision
rounded = [(e, round(x, 3), round(y, 3), round(z, 3)) for (e, x, y, z) in ref]
r_round = rmsd(rounded, ref)
print('B) Exact-zero criterion')
print('   correct pose written at PDB precision (3 decimals): RMSD = %.3e A' % r_round)
print('   exact (zero-tolerance) check passes? %s' % (r_round == 0.0))
assert r_round > 0.0
leak = rmsd([tuple(a) for a in ref], ref)
print('   copying the reference/template coordinates: RMSD = %.1f -> exact check passes: %s' % (leak, leak == 0.0))
assert leak == 0.0

print('CONCLUSION: the verdict flips on an unspecified atom-mapping convention (%.2f A vs %.2f A around a %.1f A cutoff),'
      ' a zero-tolerance check rejects a faithful rounded answer while accepting a trivial copy of the reference,'
      ' and no tolerance/mapping/reference is specified.' % (naive, sym, THRESH))
