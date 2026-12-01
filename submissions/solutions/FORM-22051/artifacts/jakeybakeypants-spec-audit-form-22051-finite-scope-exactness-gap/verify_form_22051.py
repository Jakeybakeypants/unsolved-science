from fractions import Fraction


def subsets(size):
    for mask in range(1, 1 << size):
        yield {x for x in range(size) if mask & (1 << x)}


def cover_stats(points, dimension):
    size = 1 << dimension
    sumset = {x ^ y for x in points for y in points}
    doubling = Fraction(len(sumset), len(points))
    counts = []
    for subgroup in subsets(size):
        if len(subgroup) > len(points) or 0 not in subgroup:
            continue
        if any(x ^ y not in subgroup for x in subgroup for y in subgroup):
            continue
        # Distinct cosets are disjoint. Each coset meeting points is necessary.
        cosets = {min(x ^ h for h in subgroup) for x in points}
        counts.append(len(cosets))
    return doubling, min(counts)


def main():
    cases = [cover_stats(points, dimension)
             for dimension in range(2)
             for points in subsets(1 << dimension)]
    assert len(cases) == 4
    for exponent in (1, 3):
        passed = sum(cover <= doubling ** exponent for doubling, cover in cases)
        assert passed == len(cases)
        print(f'C={exponent}: {passed}/{len(cases)} exact checks passed through dimension 1')

    doubling, cover = cover_stats({0, 1, 2}, 2)
    assert doubling == Fraction(4, 3)
    assert cover == 2
    assert doubling ** 1 < cover <= doubling ** 3
    print(f'Dimension 2, A={{0,1,2}}: K={doubling}, minimum cosets={cover}')
    print(f'C=1 fails: {doubling} < {cover}; C=3 passes this case: {cover} <= {doubling ** 3}')
    print('Exact arithmetic on the complete dimension-1 test domain cannot distinguish the bounds.')


if __name__ == '__main__':
    main()
