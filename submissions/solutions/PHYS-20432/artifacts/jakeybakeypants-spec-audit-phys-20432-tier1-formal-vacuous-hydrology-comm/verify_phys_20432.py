import random
from fractions import Fraction

# Literal implementation of the PHYS-20432 criteria:
# 'exact algebraic/numeric verification with zero approximation'.
# The spec gives no target quantity, claim schema, dataset, or tolerance,
# so the only checkable content is exact equality of rational expressions.

def literal_exact_verifier(claims):
    """Accept iff every (lhs, rhs) pair is exactly equal as a Fraction."""
    return all(Fraction(l) == Fraction(r) for l, r in claims)


def main():
    print('== PHYS-20432: tier1_formal / exact_numeric_verifier audit ==')

    # 1. Vacuous submission: a tautology passes and says nothing about
    #    hyperresolution land surface modelling or the Wood et al. comment.
    trivial = [('2/1', '2'), ('1/3', '2/6')]
    print('1. Trivial tautology accepted:', literal_exact_verifier(trivial))

    # 2. Fabricated 'water budget closure': the storage change is defined as the
    #    residual P - E - R, so closure is exact for ANY data, however unphysical.
    random.seed(1)
    n_pass = 0
    N = 1000
    for _ in range(N):
        P = Fraction(random.randint(0, 3000), 1)       # precip, mm/yr (random)
        E = Fraction(random.randint(-500, 5000), 1)    # evap, even negative/unphysical
        R = Fraction(random.randint(-500, 5000), 1)    # runoff, even negative
        dS = P - E - R                                 # defined as residual
        claim = [(str(P - E - R), str(dS))]
        n_pass += literal_exact_verifier(claim)
    print(f'2. Random unphysical water budgets passing exact closure: {n_pass}/{N}')

    # 3. Ambiguity of 'zero approximation': float vs rational semantics
    #    give opposite verdicts on the identical claim 0.1 + 0.2 = 0.3.
    float_verdict = (0.1 + 0.2) == 0.3
    exact_verdict = Fraction('0.1') + Fraction('0.2') == Fraction('0.3')
    print('3. Same claim 0.1+0.2=0.3 -> float:', float_verdict, '| exact rational:', exact_verdict)

    # 4. Any real observable a hyperresolution model produces is a float with
    #    measurement/model error, so a genuine result (e.g. 1 km vs 100 m evap,
    #    mm/yr) can never meet 'zero approximation'.
    model_1km = 512.3417
    model_100m = 512.3419
    print('4. Genuine model outputs equal exactly?', model_1km == model_100m,
          '| abs diff =', round(abs(model_1km - model_100m), 6))

    # 5. Scale of the underlying challenge: ~1e8 land cells at 1 km (~1.49e8 km2
    #    land) vs ~1e10 at 100 m; no exact answer exists for such quantities.
    land_km2 = 1.49e8
    print('5. Land cells at 1 km: %.2e, at 100 m: %.2e' % (land_km2, land_km2 * 100))

    ok = (literal_exact_verifier(trivial) and n_pass == N
          and float_verdict != exact_verdict and model_1km != model_100m)
    print('RESULT: verifier is satisfiable by vacuous claims, and cannot certify real hydrology results ->',
          'LOOPHOLE CONFIRMED' if ok else 'not confirmed')


if __name__ == '__main__':
    main()
