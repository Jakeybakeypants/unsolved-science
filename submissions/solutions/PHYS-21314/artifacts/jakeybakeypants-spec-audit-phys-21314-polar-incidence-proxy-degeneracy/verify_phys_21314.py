from fractions import Fraction as F

# Isotropic unoriented axes give uniform mu = abs(cos(inclination)).
# R is a binary orientation proxy with fixed calibration P(R=1 | mu)=mu.
# At fixed mu, the proxy and BAL detection are independent in both models.
EDGES = (F(0), F(1, 2), F(9, 10), F(1))
NO_POLAR = (F(0), F(7, 40), F(0))
WITH_POLAR = (F(1, 20), F(0), F(9, 20))


def joint_table(bal_prob):
    table = {(b, r): F(0) for b in (0, 1) for r in (0, 1)}
    for lo, hi, p in zip(EDGES, EDGES[1:], bal_prob):
        width = hi - lo
        r_one = (hi**2 - lo**2) / 2
        for b, rate in ((0, 1 - p), (1, p)):
            table[b, 0] += rate * (width - r_one)
            table[b, 1] += rate * r_one
    return table


def polar_fraction_among_bals(bal_prob, table):
    polar_bal_mass = (EDGES[-1] - EDGES[-2]) * bal_prob[-1]
    return polar_bal_mass / (table[1, 0] + table[1, 1])


def main():
    a = joint_table(NO_POLAR)
    b = joint_table(WITH_POLAR)
    assert a == b == {(0, 0): F(479, 1000), (0, 1): F(451, 1000),
                      (1, 0): F(21, 1000), (1, 1): F(49, 1000)}
    assert sum(a.values()) == 1
    pa = polar_fraction_among_bals(NO_POLAR, a)
    pb = polar_fraction_among_bals(WITH_POLAR, b)
    assert (pa, pb) == (0, F(9, 14))
    print('Shared exact joint probabilities (BAL, proxy):',
          {key: str(value) for key, value in a.items()})
    for r in (0, 1):
        print(f'P(BAL=1 | proxy={r}) = {a[1, r] / (a[0, r] + a[1, r])}')
    print(f'P(BAL=1 | polar): model A = {NO_POLAR[-1]}, model B = {WITH_POLAR[-1]}')
    print(f'P(polar | BAL=1): model A = {pa}, model B = {pb}')
    print('Identical joint laws imply identical likelihoods for every iid sample of the observed pair.')


if __name__ == '__main__':
    main()
