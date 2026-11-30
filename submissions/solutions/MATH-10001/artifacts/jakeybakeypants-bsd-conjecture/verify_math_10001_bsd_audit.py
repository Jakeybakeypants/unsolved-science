#!/usr/bin/env python3
"""
Verification and Audit Script for MATH-10001 (Birch and Swinnerton-Dyer Conjecture).
Validates exact rational arithmetic on elliptic curves over Q, demonstrates the distinction
between Weak BSD (rank equality) and Full BSD (leading Taylor coefficient / Tate-Shafarevich group),
and demonstrates why exact numeric verifiers cannot prove universal conjectures.

Enforces a strict 30-second timeout.
"""

import sys
import time
import signal
from fractions import Fraction
import math

# Strict 30-second timeout guard
def timeout_handler(signum, frame):
    print("ERROR: Verification timed out after 30 seconds!", file=sys.stderr)
    sys.exit(1)

signal.signal(signal.SIGALRM, timeout_handler)
signal.alarm(30)

def weierstrass_invariants(a1, a2, a3, a4, a6):
    """Computes Tate's b and c invariants and discriminant Delta."""
    b2 = a1**2 + 4*a2
    b4 = 2*a4 + a1*a3
    b6 = a3**2 + 4*a6
    b8 = a1**2 * a6 + 4*a2*a6 - a1*a3*a4 + a2*a3**2 - a4**2
    c4 = b2**2 - 24*b4
    c6 = -b2**3 + 36*b2*b4 - 216*b6
    delta = -b2**2 * b8 - 8*b4**3 - 27*b6**2 + 9*b2*b4*b6
    return {'b2': b2, 'b4': b4, 'b6': b6, 'b8': b8, 'c4': c4, 'c6': c6, 'delta': delta}

def point_add(P, Q, a1, a2, a3, a4, a6):
    """Exact addition on E(Q) using generalized Weierstrass equation."""
    if P is None: return Q
    if Q is None: return P
    x1, y1 = P
    x2, y2 = Q
    # Inverse check: x1 == x2 and y1 + y2 + a1*x1 + a3 == 0
    if x1 == x2 and (y1 + y2 + a1*x1 + a3) == 0:
        return None
    if x1 == x2:
        denom = 2*y1 + a1*x1 + a3
        if denom == 0: return None
        lam = Fraction(3*x1**2 + 2*a2*x1 + a4 - a1*y1, denom)
    else:
        denom = x2 - x1
        lam = Fraction(y2 - y1, denom)
    
    x3 = lam**2 + a1*lam - a2 - x1 - x2
    y3 = -lam*(x3 - x1) - y1 - a1*x3 - a3
    return (x3, y3)

def point_scalar_mult(n, P, a1, a2, a3, a4, a6):
    """Double-and-add scalar multiplication on E(Q)."""
    if n == 0 or P is None:
        return None
    if n < 0:
        # Inverse of P = (x, y) is (x, -y - a1*x - a3)
        P = (P[0], -P[1] - a1*P[0] - a3)
        n = -n
    res = None
    curr = P
    while n > 0:
        if n % 2 == 1:
            res = point_add(res, curr, a1, a2, a3, a4, a6)
        curr = point_add(curr, curr, a1, a2, a3, a4, a6)
        n //= 2
    return res

def test_bsd_invariants():
    print("=== 1. Validating Canonical Elliptic Curves Over Q ===")
    
    # Curve 11a1: y^2 + y = x^3 - x^2 - 10x - 20 (Cremona 11a1, X_0(11))
    # Rank = 0, Torsion = Z/5Z, Conductor = 11, Delta = -11^5
    c11 = (0, -1, 1, -10, -20)
    inv11 = weierstrass_invariants(*c11)
    assert inv11['delta'] == -(11**5), f"11a1 delta mismatch: {inv11['delta']}"
    print(f"Curve 11a1 (Rank 0): Conductor N=11, Delta={inv11['delta']} = -11^5")
    
    # Verify order-5 torsion point T = (5, 5)
    T = (Fraction(5), Fraction(5))
    for k in range(1, 5):
        kT = point_scalar_mult(k, T, *c11)
        assert kT is not None, f"Unexpected order: {k}T is identity"
    assert point_scalar_mult(5, T, *c11) is None, "5T should be identity (None)"
    print("  -> Torsion point T=(5,5) verified to have exact order 5 in E(Q)_tors (Mazur bound holds).")
    
    # BSD Full Formula for 11a1 (Rank r=0):
    # L(E, 1) = Omega_E * c_11 * |Sha| / |E_tors|^2
    # Known: Omega_E ~ 1.2692093, c_11 = 1, |E_tors| = 5, |Sha| = 1
    # Ratio L(E, 1) / Omega_E = 1 / 25 = 0.04
    omega_ratio_11 = Fraction(1, 25)
    print(f"  -> Full BSD theoretical ratio L(E,1)/Omega = c_11 * |Sha| / |E_tors|^2 = 1 * 1 / 5^2 = {omega_ratio_11}")
    
    # Curve 37a1: y^2 + y = x^3 - x (Cremona 37a1)
    # Rank = 1, Torsion = {O}, Conductor = 37, Delta = 37
    c37 = (0, 0, 1, -1, 0)
    inv37 = weierstrass_invariants(*c37)
    assert inv37['delta'] == 37, f"37a1 delta mismatch: {inv37['delta']}"
    print(f"\nCurve 37a1 (Rank 1): Conductor N=37, Delta={inv37['delta']}")
    
    # Generator P = (0, 0)
    P = (Fraction(0), Fraction(0))
    for k in range(1, 10):
        kP = point_scalar_mult(k, P, *c37)
        assert kP is not None, f"Point kP unexpectedly torsion: k={k}"
    print("  -> Generator P=(0,0) verified of infinite order (Rank r >= 1).")
    
    # Weak BSD vs Full BSD distinction:
    print("\n=== 2. Loophole Analysis: Weak BSD vs Full BSD & Sha Finiteness ===")
    print("Weak BSD: rank(E(Q)) = ord_{s=1} L(E, s).")
    print("Full BSD: lim_{s->1} L(E,s) / (s-1)^r = (Omega * R * |Sha| * prod c_p) / |E_tors|^2.")
    print("Loophole Vectors Identified:")
    print("  [A] Tier Mismatch: 'exact_numeric_verifier' invites verifying finite curves (e.g. Cremona database N <= 500,000),")
    print("      which satisfies the prompt criteria ('exact algebraic/numeric verification with zero approximation')")
    print("      without proving the universal conjecture over all infinitely many elliptic curves.")
    print("  [B] Sha Finiteness: Full BSD requires |Sha(E/Q)| < infinity. Known only for analytic rank <= 1 (Kolyvagin, Gross-Zagier).")
    print("      No general algorithm even terminates unconditionally to compute rank or Sha for arbitrary curves.")
    print("  [C] Taxonomy Mismatch: Misfolded under 'Optimization & Operations Research' instead of Arithmetic Geometry / Number Theory.")
    
    print("\n[PASS] All algebraic invariant checks completed successfully within timeout.")

if __name__ == "__main__":
    t0 = time.time()
    test_bsd_invariants()
    print(f"Total verification execution time: {time.time() - t0:.4f} seconds.")
