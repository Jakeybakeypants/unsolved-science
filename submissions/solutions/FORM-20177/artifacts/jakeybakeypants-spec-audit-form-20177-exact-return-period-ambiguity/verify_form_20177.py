from fractions import Fraction as Q


def step(state, d):
    a, b = state
    return ((2 + 2*d + 2*a + (8-d)*b) / (1 + 4*a + b), a)


def return_residual(state, d):
    returned = step(step(state, d), d)
    return tuple(x-y for x, y in zip(returned, state))


fixed = (Q(2), Q(2))
cycle = (Q(1), Q(4))
zero = (Q(0), Q(0))
for d in (0, 2):
    assert step(fixed, d) == fixed
    residual = return_residual(fixed, d)
    assert residual == zero
    # For a nonfixed two-step return, subtracting the cleared
    # equations gives a+b = gamma-A-beta over C. Substitution
    # gives ab = (alpha+beta*(a+b))/(B-C).
    alpha, beta, gamma = Q(2+2*d), Q(2), Q(8-d)
    A, B, C = Q(1), Q(4), Q(1)
    total = (gamma-A-beta)/C
    product = (alpha+beta*total)/(B-C)
    discriminant = total**2 - 4*product
    print(f'd={d}: fixed state {fixed} has exact two-step residual {residual}')
    print(f'd={d}: a distinct orbit requires sum={total}, product={product}, discriminant={discriminant}')
    if d == 0:
        assert discriminant == 9
        assert sum(cycle) == total and cycle[0]*cycle[1] == product
        assert step(cycle, d) == cycle[::-1] != cycle
        assert return_residual(cycle, d) == zero
        print('d=0: (1, 4) -> (4, 1) -> (1, 4), exact least period 2')
    else:
        assert discriminant == -7
        print('d=2: no real distinct two-cycle; the exact fixed-point return still has zero residual')
