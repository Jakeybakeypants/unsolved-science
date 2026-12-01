from fractions import Fraction as F

# PHYS-21443 audit: the spec defines no target claim, so an 'exact numeric' check
# can be satisfied by tautologies, and by BOTH sides of the title's 'or' question.

def q_from_a_powerlaw(n, t):
    # a(t)=t^n -> H=n/t, Hdot=-n/t^2, q=-1-Hdot/H^2 (exact rational arithmetic)
    H = n / t
    Hdot = -n / (t * t)
    return -1 - Hdot / (H * H)

def q_from_w(w):
    return (1 + 3 * w) / 2

# --- Exploit 1: a pure identity passes 'exact algebraic verification, zero approximation'
bad = 0
for n in [F(1, 2), F(2, 3), F(1), F(2), F(7, 5)]:
    for t in [F(1), F(3, 2), F(10)]:
        w = F(2, 3) / n - 1          # from n = 2/(3(1+w))
        if q_from_a_powerlaw(n, t) != q_from_w(w):
            bad += 1
print('Exploit 1: FRW identity q=-1-Hdot/H^2 == (1+3w)/2 exact mismatches =', bad)
print('  -> a textbook tautology passes the stated exact criterion; it says nothing about quenching.')

# --- Exploit 2: both rival hypotheses in the title satisfy the same exact criterion
# Hypothesis B (quantum occupation): thermal massless Bose/Fermi gas, w=1/3, q=1
q_B = q_from_w(F(1, 3))
# Hypothesis A (particle production): Prigogine creation pressure
# p_c = -(Gamma/3H)(rho+p); eps = Gamma/(3H); w_eff = w - eps(1+w); w=1/3
def q_A(eps):
    w_eff = F(1, 3) - eps * (1 + F(1, 3))
    return q_from_w(w_eff)
print('Exploit 2: q_B =', q_B, ' q_A(eps=0) =', q_A(F(0)), ' equal:', q_A(F(0)) == q_B)
print('  q_A(eps=1) =', q_A(F(1)), '(de Sitter-like q=-1)')

# --- Exploit 3: the single free parameter eps is unidentifiable: any target q<=1 is hit exactly
fails = 0
targets = [F(k, 7) for k in range(-40, 8)]   # many rational targets <= 1
for qs in targets:
    eps = (1 - qs) / 2                       # q_A = 1 - 2*eps
    if q_A(eps) != qs:
        fails += 1
print('Exploit 3: targets tried =', len(targets), ' exact hits missed =', fails)
print('  -> particle-production model reproduces ANY deceleration parameter q<=1 exactly;')
print('     the "relate to the deceleration parameter" part is unidentifiable without a')
print('     specified Gamma(t), T-quench threshold, or observational constraint.')

assert bad == 0 and fails == 0 and q_A(F(0)) == q_B
print('PROOF: exact verification is satisfied by tautologies and by both mutually-exclusive hypotheses.')
