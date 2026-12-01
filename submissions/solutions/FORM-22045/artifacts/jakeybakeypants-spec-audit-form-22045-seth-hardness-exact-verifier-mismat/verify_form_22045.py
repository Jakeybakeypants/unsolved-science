import itertools
import math

# FORM-22045: 'Hardness of Easy Problems: Basing Hardness on SETH' (invited talk).
# Catalog: tier1_formal + exact_numeric_verifier, 'exact algebraic/numeric verification
# with zero approximation'.  The scientific content is a CONDITIONAL, ASYMPTOTIC,
# for-all-epsilon statement (e.g. OV has no O(n^(2-eps)) algorithm unless SETH fails).
# An exact numeric checker can only certify finite instances, so it can be satisfied
# vacuously.

def ov(A, B):
    return any((a & b) == 0 for a in A for b in B)

def sat_bruteforce(clauses, n):
    for x in range(1 << n):
        ok = True
        for cl in clauses:
            if not any(((x >> (abs(l) - 1)) & 1) == (1 if l > 0 else 0) for l in cl):
                ok = False
                break
        if ok:
            return True
    return False

def half_vec(assign_bits, var_offset, nvars, clauses):
    v = 0
    for j, cl in enumerate(clauses):
        sat = False
        for l in cl:
            var = abs(l) - 1
            if var_offset <= var < var_offset + nvars:
                val = (assign_bits >> (var - var_offset)) & 1
                if val == (1 if l > 0 else 0):
                    sat = True
                    break
        if not sat:
            v |= (1 << j)
    return v

def sat_to_ov(clauses, n):
    h = n // 2
    A = [half_vec(a, 0, h, clauses) for a in range(1 << h)]
    B = [half_vec(b, h, n - h, clauses) for b in range(1 << (n - h))]
    return A, B

# ---- Part 1: exact finite check of the SETH->OV reduction passes with zero error,
# yet it says nothing about the asymptotic conditional claim.
state = 12345
def rnd():
    global state
    state = (state * 1103515245 + 12345) % (2 ** 31)
    return state

checked = 0
mismatch = 0
for _ in range(400):
    n = 4 + rnd() % 5
    m = 3 + rnd() % 14
    clauses = []
    for _ in range(m):
        vs = [1 + rnd() % n for _ in range(3)]
        clauses.append([v if rnd() % 2 else -v for v in vs])
    A, B = sat_to_ov(clauses, n)
    if ov(A, B) != sat_bruteforce(clauses, n):
        mismatch += 1
    checked += 1
print('Part1: exact reduction checks:', checked, 'mismatches:', mismatch)

# ---- Part 2: a lookup-table 'algorithm' passes exhaustive exact verification on a
# finite benchmark and shows a fitted exponent of 0 << 2 (a bogus 'refutation' of the
# OV conjecture), while the honest algorithm fits exponent 2.
d_bits = 2
vals = list(range(1 << d_bits))
ns = [1, 2, 3, 4]
ops_table = []
ops_brute = []
all_exact = True
total = 0
for n in ns:
    table = {}
    for A in itertools.product(vals, repeat=n):
        for B in itertools.product(vals, repeat=n):
            table[(A, B)] = ov(A, B)
    for (A, B), ans in table.items():
        got = table[(A, B)]  # one lookup, O(1) 'operations'
        if got != ov(A, B):
            all_exact = False
        total += 1
    ops_table.append(1)
    ops_brute.append(n * n)

def slope(xs, ys):
    lx = [math.log(x) for x in xs]
    ly = [math.log(y) for y in ys]
    mx = sum(lx) / len(lx)
    my = sum(ly) / len(ly)
    return sum((a - mx) * (b - my) for a, b in zip(lx, ly)) / sum((a - mx) ** 2 for a in lx)

print('Part2: instances exactly verified:', total, 'all exact:', all_exact)
print('Part2: honest brute-force exponent:', round(slope(ns, ops_brute), 3))
print('Part2: lookup-table exponent:', round(slope(ns, ops_table), 3), '(< 2-eps for any eps)')
print('Conclusion: zero-approximation exact checks accept a table that fits OV in O(1) ops;')
print('the asymptotic, conditional SETH claim is not machine-checkable by this adapter.')
assert mismatch == 0 and all_exact
assert abs(slope(ns, ops_brute) - 2.0) < 1e-9 and abs(slope(ns, ops_table)) < 1e-9
