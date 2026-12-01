from fractions import Fraction
import math

STATEMENT = ('Peer-reviewed open frontier (2010, 28 citations) in Mathematics \u203a Dynamical Systems. '
             'Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.')
CRITERIA = ('Formal proof (Lean 4 / Coq) or exact algebraic/numeric verification with zero approximation, '
            'submitted via reproducible PR.')

def exact_check(claim_name, orbit_fn, deriv_fn, x0, n, expected_product):
    # Literal reading of the criteria: exact rational arithmetic, zero approximation.
    x = Fraction(x0)
    prod = Fraction(1)
    for _ in range(n):
        prod *= deriv_fn(x)
        x = orbit_fn(x)
    ok = (prod == expected_product)
    print(f'[{claim_name}] exact product of derivatives over {n} steps == {expected_product}: {ok}')
    return ok

# Claim A: doubling map, UNIFORMLY expanding (derivative 2 everywhere). Not non-uniform hyperbolicity.
n = 200
okA = exact_check('doubling map x->2x mod 1 (uniformly expanding)',
                  lambda x: (2 * x) % 1, lambda x: Fraction(2), Fraction(1, 3), n, Fraction(2) ** n)

# Claim B: Manneville-Pomeau-type map at its neutral fixed point 0: f(x)=x+x^2, f'(0)=1.
# Lyapunov exponent exactly 0 along this orbit: NOT hyperbolic at all.
okB = exact_check('x->x+x^2 at neutral fixed point 0 (zero exponent)',
                  lambda x: x + x * x, lambda x: 1 + 2 * x, Fraction(0), n, Fraction(1))

# Claim C: a trivial tautology that a formal-proof reading also accepts.
okC = (Fraction(1, 3) + Fraction(2, 3) == 1)
print('[tautology 1/3+2/3==1] exact check:', okC)

lam_A = math.log(2)
print('Lyapunov exponent A = log 2 =', round(lam_A, 6), '(uniform, constant on every orbit)')
print('Lyapunov exponent B = 0.0 (neutral)')
print('Statement length (chars):', len(STATEMENT), '| mentions any concrete theorem/conjecture/map:',
      any(w in STATEMENT.lower() for w in ('conjecture', 'theorem', 'diffeomorphism', 'lyapunov', 'measure', 'exponent')))
print('Criteria define target statement, tolerance class, or input schema:',
      any(w in CRITERIA.lower() for w in ('target', 'lyapunov', 'pesin', 'schema', 'conjecture')))
assert okA and okB and okC
print('RESULT: three mutually unrelated claims (uniform hyperbolic, neutral, tautology) all pass the literal criteria; '
      'no target of FORM-20156 (non-uniform hyperbolicity) is encoded, so acceptance is vacuous.')
