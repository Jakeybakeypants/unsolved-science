from fractions import Fraction
from itertools import product
from math import comb, isqrt


def root_flux_three(loads):
    root, left, right = loads
    return max(0, root + max(0, left - 1) + max(0, right - 1) - 1)


def stats_three(values):
    flux = [root_flux_three(loads) for loads in product(values, repeat=3)]
    return Fraction(sum(x > 0 for x in flux), len(flux)), Fraction(sum(flux), len(flux))


steady = (1,)
burst = (0, 2)
assert Fraction(sum(steady), len(steady)) == Fraction(sum(burst), len(burst)) == 1
assert stats_three(steady) == (0, 0)
assert stats_three(burst) == (Fraction(5, 8), Fraction(9, 8))
print('Same conditioned critical binary Galton-Watson tree law and same mean arrival load: 1')
print('n=3 exact (P(root flux > 0), E[root flux]): steady = (0, 0); burst = (5/8, 9/8)')
print('Steady load has identically zero root flux at every size.')

# Under burst load, K counts vertices with two cars. At most n cars park,
# so root flux is at least max(0, 2*K - n) for every tree shape.
for n in (3, 31, 127, 1023):
    cutoff = isqrt((n - 1) // 2) + 1
    ways = [comb(n, k) for k in range(n + 1)]
    mean_bound = Fraction(sum(max(0, 2*k - n) * w for k, w in enumerate(ways)), 1 << n)
    tail_bound = Fraction(sum(w for k, w in enumerate(ways) if 2*k - n >= cutoff), 1 << n)
    assert mean_bound == Fraction(n * comb(n - 1, (n - 1) // 2), 1 << n)
    # For S = 2*K - n, moments E[S^2]=n and E[S^4]=3*n^2-2*n.
    # Paley-Zygmund on S^2, then symmetry, gives this one-sided bound.
    uniform_bound = Fraction(n, 8 * (3*n - 2))
    assert tail_bound >= uniform_bound > Fraction(1, 24)
    print(f'n={n}: E[burst flux] >= {float(mean_bound):.6f}; P(burst flux >= {cutoff}) >= {float(tail_bound):.6f} (exact bounds displayed rounded)')

print('Across odd n, the burst flux exceeds a growing cutoff with probability greater than 1/24; it is not tight.')
print('This certifies a specification ambiguity, not acceptance by a deployed verifier.')
