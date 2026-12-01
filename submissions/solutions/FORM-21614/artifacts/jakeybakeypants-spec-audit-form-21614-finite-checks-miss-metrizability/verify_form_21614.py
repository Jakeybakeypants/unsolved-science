from itertools import product


def generated_open_sets(basis):
    open_sets = {0}
    for neighborhood in basis:
        open_sets |= {previous | neighborhood for previous in open_sets}
    return open_sets


def main():
    for size in (2, 4, 8, 12):
        points = [i * (abs(i) + 3) for i in range(-(size // 2), size // 2)]
        radius = min(right - left for left, right in zip(points, points[1:]))
        usual_basis = []
        lower_limit_basis = []
        for index, center in enumerate(points):
            usual = sum(1 << j for j, point in enumerate(points)
                        if center - radius < point < center + radius)
            lower_limit = sum(1 << j for j, point in enumerate(points)
                              if center <= point < center + radius)
            assert usual == lower_limit == 1 << index
            usual_basis.append(usual)
            lower_limit_basis.append(lower_limit)

        usual_opens = generated_open_sets(usual_basis)
        lower_limit_opens = generated_open_sets(lower_limit_basis)
        assert usual_opens == lower_limit_opens == set(range(1 << size))

        distances = [[abs(x - y) for y in points] for x in points]
        indices = range(size)
        for i, j in product(indices, repeat=2):
            assert distances[i][j] >= 0
            assert (distances[i][j] == 0) == (i == j)
            assert distances[i][j] == distances[j][i]
            ball = sum(1 << k for k in indices if distances[i][k] < radius)
            assert ball == usual_basis[i] == lower_limit_basis[i]
        for i, j, k in product(indices, repeat=3):
            assert distances[i][k] <= distances[i][j] + distances[j][k]
        print(f'n={size}: {len(usual_opens)} identical open sets, '
              f'{size ** 3} exact triangle checks passed for the shared metric')

    print('For every finite real subset, a positive radius no larger than the smallest gap isolates each point in both topologies. Singletons and the empty set are immediate.')
    print('Both ambient spaces are first-countable GO-spaces, hence k-spaces. A convergent sequence with its limit gives the compact witness for any failure of closedness.')
    print('The usual real line is metrizable. The lower-limit real line has dense rationals, but any base needs a distinct member with minimum x for each real x, by refining [x, x+1) at x.')
    print('The lower-limit real line is therefore separable without a countable base, which rules out every compatible metric.')


if __name__ == '__main__':
    main()
