from fractions import Fraction as Q


def moment(intervals, k):
    return sum((density * (b ** (k + 1) - a ** (k + 1)) / (k + 1)
                for a, b, density in intervals), Q(0))


def central_cut(intervals):
    mass = moment(intervals, 0)
    left = sum((density * (min(b, Q(0)) - a)
                for a, b, density in intervals if a < 0), Q(0))
    density = sum((d for a, b, d in intervals if a < 0 < b), Q(0))
    assert mass == 1 and left == Q(1, 2)
    return density / min(left, mass - left)


unit = [(Q(-1), Q(1), Q(1, 2))]
print('All computations are exact rational arithmetic in dimension two.')
print('Case 1: log-concave rectangles, testing the cut x <= 0')
for L in (1, 10, 1000, 1000000):
    x = [(Q(-L), Q(L), Q(1, 2 * L))]
    assert moment(x, 1) == moment(unit, 1) == 0
    largest_variance = max(moment(x, 2), moment(unit, 2))
    cut = central_cut(x)
    assert cut == Q(1, L)
    assert largest_variance * cut ** 2 == Q(1, 3)
    print(f'L={L}: h <= {cut}; covariance-normalized cut ratio squared = {largest_variance * cut ** 2}')

print('Case 2: identity covariance after uniform dilation, but no log-concavity')
for N in (2, 10, 1000, 1000000):
    eps = Q(1, N)
    lobe = eps / 2 + (1 - eps) * Q(7, 4)
    cuts = [Q(-1), Q(-5, 7), Q(-3, 7), Q(3, 7), Q(5, 7), Q(1)]
    densities = [eps / 2, lobe, eps / 2, lobe, eps / 2]
    x = list(zip(cuts, cuts[1:], densities))
    assert moment(x, 0) == moment(unit, 0) == 1
    assert moment(x, 1) == moment(unit, 1) == 0
    assert moment(x, 2) == moment(unit, 2) == Q(1, 3)
    assert densities[2] < densities[1] == densities[3]
    # The midpoint of the equal-density lobe midpoints violates log-concavity.
    # The independent product has covariance I/3. Dilation by sqrt(3)
    # gives covariance I and divides each boundary-to-mass ratio by sqrt(3).
    cut = central_cut(x)
    assert cut == eps
    isotropic_cut_squared = cut ** 2 / 3
    assert isotropic_cut_squared == Q(1, 3 * N * N)
    print(f'N={N}: isotropic h squared <= {isotropic_cut_squared}')

print('Each family drives a valid cut upper bound to zero when one required hypothesis is omitted.')