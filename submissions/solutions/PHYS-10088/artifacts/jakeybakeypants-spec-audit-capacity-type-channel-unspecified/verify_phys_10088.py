import math
from fractions import Fraction


def h(x):
    if x <= 0 or x >= 1:
        return 0.0
    return -x * math.log2(x) - (1 - x) * math.log2(1 - x)


# ---------------------------------------------------------------
# 1. Exact 'capacity of a quantum channel' claims that already satisfy
#    the stated criterion ('exact algebraic verification, zero approximation')
#    while leaving the actual open problem untouched.
# ---------------------------------------------------------------
def erasure_Q_exact(e: Fraction) -> Fraction:
    # Q of the quantum erasure channel (degradable for e<=1/2): 1-2e
    return max(Fraction(0), 1 - 2 * e)


def erasure_coherent_info_float(e):
    # S(B) - S(E) with maximally mixed input: B has flag entropy h(e) + (1-e)*1,
    # E has flag entropy h(e) + e*1
    SB = h(e) + (1 - e) * 1.0
    SE = h(e) + e * 1.0
    return SB - SE


e = Fraction(1, 4)
exact = erasure_Q_exact(e)
flt = erasure_coherent_info_float(float(e))
print("[1] Erasure channel e=1/4: exact Q =", exact, " float coherent info =", flt)
assert exact == Fraction(1, 2) and abs(flt - 0.5) < 1e-12
print("    -> A zero-approximation exact result for 'a quantum channel capacity' exists trivially;")
print("       spec does not say which channel, so this would formally satisfy the criteria.")


def dephasing_Q(p):
    return 1 - h(p)


print("[1b] Dephasing p=0.1: Q = 1-h(p) =", dephasing_Q(0.1), "(also known exactly; again trivially 'solved')")


# ---------------------------------------------------------------
# 2. Single-letter coherent information Q^(1) is a numerically exact
#    quantity that is NOT the quantum capacity (Q = lim (1/n) Q^(1)(N^{(x)n)),
#    but a spec that never fixes the capacity type cannot reject it.
# ---------------------------------------------------------------
def Q1_depol(p):
    # Pauli-depolarizing qubit channel: (1-p) rho + p/3 (XrX + YrY + ZrZ); hashing bound
    return 1 - h(p) - p * math.log2(3)


lo, hi = 0.1, 0.25
for _ in range(200):
    mid = (lo + hi) / 2
    if Q1_depol(mid) > 0:
        lo = mid
    else:
        hi = mid
p_hash = lo
p_antideg = 0.25  # channel is 2-extendible / antidegradable for p >= 1/4 => Q = 0
print("[2] Hashing-bound zero crossing of Q^(1) for depolarizing channel: p* = %.6f" % p_hash)
print("    Q = 0 rigorously only for p >= %.2f (antidegradable)" % p_antideg)
print("    Interval of p where single-letter value gives 0 but Q is NOT established: (%.4f, %.2f)" % (p_hash, p_antideg))
print("    At p=0.2: Q^(1) = %.6f (<0, clipped to 0) -- an 'exact' checker would accept" % Q1_depol(0.2))
print("    'Q=0' there, though degenerate-code/superadditivity results show Q^(1)=0 does not imply Q=0.")
assert Q1_depol(0.2) < 0 and p_hash < p_antideg

# ---------------------------------------------------------------
# 3. Same physical channel, many distinct 'capacities' (Q, Q^(1), C, P, Q_E, ...)
# ---------------------------------------------------------------
p = 0.1
vals = {
    "Q^(1) (coherent info, single-letter)": Q1_depol(p),
    "Q_E-assisted-type quantity not even comparable": 1 + (1 - p) * math.log2(1 - p) + 0.0,
    "classical Holevo-type upper scale (1 qubit log2 d)": 1.0,
}
for k, v in vals.items():
    print("[3] p=0.1 %-52s %.6f" % (k, v))
print("    The spec string 'The capacity of a quantum channel' maps to all of these; no verifier can pick one.")
print("RESULT: spec lacks channel class, capacity type, and an accept/reject predicate; exact-numeric criterion is gameable.")
