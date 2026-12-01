import math

# Pure standard-library script (math only): no numpy/scipy required.

spec = {
    'title': 'Specific models of quark-gluon plasma formation',
    'subfield': 'Astrophysics & Cosmology',
    'statement': 'Do gluons saturate when their occupation number is large? Do gluons form a dense system called colour glass condensate? What are the signatures and evidences for the Balitsky-Fadin-Kuraev-Lipatov (BFKL), Balitsky-Kovchegov (BK), Catani-Ciafaloni-Fiorani-Marchesini (CCFM) evolution equations?',
    'tier': 'tier1_formal',
    'adapter': 'exact_numeric_verifier',
    'criteria': 'Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, submitted via reproducible PR.',
    'source_anchor': 'Nuclear_physics',
}

print('=== A. Structural mismatches in the spec ===')
st = spec['statement'].lower()
print('question marks in statement      :', st.count('?'), '(three separate, unranked questions)')
print('digits/thresholds in statement   :', sum(c.isdigit() for c in st), '(no quantity, observable, or accuracy target)')
print("'plasma' in statement            :", 'plasma' in st, '| title is about QGP formation')
print("'formation' in statement         :", 'formation' in st)
print('subfield:', spec['subfield'], '| source anchor:', spec['source_anchor'], '(QCD/nuclear, not astro/cosmo)')
print('tier/adapter:', spec['tier'], '/', spec['adapter'], '-> verifier repo is only pending/, no input schema')

print()
print('=== B. Trivial exact-numeric check that satisfies the stated criteria ===')

def digamma(x):
    # recurrence up to x>=15, then asymptotic expansion
    r = 0.0
    while x < 15.0:
        r -= 1.0 / x
        x += 1.0
    x2 = 1.0 / (x * x)
    return r + math.log(x) - 0.5 / x - x2 * (1/12 - x2 * (1/120 - x2 * (1/252 - x2 * (1/240 - x2 / 132))))

# LO BFKL characteristic function chi(g) = 2psi(1) - psi(g) - psi(1-g); chi(1/2) = 4 ln 2 (textbook identity)
chi_half = 2 * digamma(1.0) - 2 * digamma(0.5)
print('chi(1/2)       =', repr(chi_half))
print('4 ln 2         =', repr(4 * math.log(2)))
print('abs difference =', abs(chi_half - 4 * math.log(2)))
print('bit-exact equal in floats? ', chi_half == 4 * math.log(2),
      '-> literal "zero approximation" is not well-defined for floats; any tolerance is arbitrary')
print('Passing an "exact numeric verification" of this 1970s identity answers none of the 3 questions.')

print()
print('=== C. Mutually incompatible toy models all "verify" gluon saturation ===')

def rk4(f, n0, Y, h=0.02):
    n = n0
    steps = int(round(Y / h))
    for _ in range(steps):
        k1 = f(n)
        k2 = f(n + 0.5 * h * k1)
        k3 = f(n + 0.5 * h * k2)
        k4 = f(n + h * k3)
        n += h * (k1 + 2 * k2 + 2 * k3 + k4) / 6.0
    return n

N0 = 1e-3
logistic = rk4(lambda n: n - n**2, N0, 80.0)            # BK-like toy
cubic = rk4(lambda n: n - n**3, N0, 80.0)               # different nonlinearity
rate = rk4(lambda n: 0.37 * n * (1 - n), N0, 80.0)      # arbitrary rate
omega = 4 * math.log(2) * 0.2                           # linear BFKL growth exponent
bfkl_Y = 20.0
bfkl = N0 * math.exp(omega * bfkl_Y)
print('toy1 dN/dY=N-N^2          -> N(Y=80) =', round(logistic, 12))
print('toy2 dN/dY=N-N^3          -> N(Y=80) =', round(cubic, 12))
print('toy3 dN/dY=0.37N(1-N)     -> N(Y=80) =', round(rate, 12))
print('linear BFKL, Y=20         -> N =', round(bfkl, 3), '(>>1: unitarity violated, no saturation)')
ok = all(abs(v - 1) < 1e-6 for v in (logistic, cubic, rate))
print('All three unrelated nonlinear toys saturate at N=1:', ok)
print('Spec has no required equation, kernel, running coupling, dataset (HERA/LHC), or observable, so a verifier cannot')
print('distinguish toy models from real BK/CCFM; the yes/no and "signatures and evidences" parts are empirical')
print('and not exact-verifiable.')
