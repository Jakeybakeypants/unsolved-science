import math

# Exact Gaussian-integer arithmetic (Python ints, no floats, no overflow).
def gmul(a, b):
    return (a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0])

def gadd(a, b):
    return (a[0] + b[0], a[1] + b[1])

def gneg(a):
    return (-a[0], -a[1])

def norm(a):
    return a[0] * a[0] + a[1] * a[1]

def powers(z, count):
    out = []
    cur = (1, 0)
    for _ in range(count):
        cur = gmul(cur, z)
        out.append(cur)
    return out

# Indiscrete topology on the additive group G = C (modelled on Z[i]):
# the only open sets are the empty set and G.
# Every neighbourhood base of any point x is {G}.
def nbhd_base(x):
    return [lambda w: True]

def converges_to(seq, L):
    # Standard definition: for every nbhd U of L, a tail of seq lies in U.
    for U in nbhd_base(L):
        ok = any(all(U(seq[n]) for n in range(N, len(seq))) for N in range(len(seq)))
        if not ok:
            return False
    return True

# Group-topology axioms for the indiscrete topology: preimage of G under
# addition and negation is G x G and G, which are open. Verified on samples.
def is_group_topology_indiscrete():
    pts = [(a, b) for a in range(-3, 4) for b in range(-3, 4)]
    for x in pts:
        for y in pts:
            if not nbhd_base(0)[0](gadd(x, y)):
                return False
        if not nbhd_base(0)[0](gneg(x)):
            return False
    return True

print('indiscrete topology is a group topology (sampled check):', is_group_topology_indiscrete())

zs = [(2, 0), (1, 1), (2, 1), (5, 12), (3, -7)]
all_pass = True
for z in zs:
    seq = powers(z, 200)
    to0 = converges_to(seq, (0, 0))
    to1 = converges_to(seq, (1, 0))
    tow = converges_to(seq, (123456789, -987654321))
    print('z=%s |z|=%.3f: z^n->0: %s, z^n->1: %s, z^n->arbitrary w: %s'
          % (z, math.sqrt(norm(z)), to0, to1, tow))
    all_pass = all_pass and to0 and to1 and tow

# Contrast: in the Euclidean topology, |z|>1 sequences do NOT converge to 0.
# Exact integer norms N(z^n) = N(z)^n are unbounded.
z = (2, 1)
norms = [norm(p) for p in powers(z, 30)]
print('Euclidean: N((2+i)^n) at n=1,10,30 =', norms[0], norms[9], norms[29])
print('Euclidean: sequence unbounded, so it cannot converge to 0:', norms[29] > 10 ** 20)

# Hausdorff failure: 0 and 1 cannot be separated by disjoint open sets.
sep = False  # only nonempty open set is G; any two nonempty opens intersect
print('0 and 1 separable by disjoint open sets in indiscrete topology:', sep)

print('LOOPHOLE: the literal criterion (a group topology on C making z^n converge)')
print('is satisfied for EVERY z, including |z|>1, by the indiscrete topology:', all_pass)
print('Limits are not unique, and the finite exact check of terms cannot detect this.')
assert all_pass and not sep
