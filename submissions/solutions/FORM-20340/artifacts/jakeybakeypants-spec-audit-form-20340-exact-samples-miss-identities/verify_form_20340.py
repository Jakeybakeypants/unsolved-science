from math import prod


def main():
    points = tuple(range(6))
    roots = sorted((set(points) | {x*x for x in points}) - {0})

    def honest(x):
        return x

    def counterfeit(x):
        return x + x*x*prod(x-r for r in roots)

    def transcript(f):
        return [(x, f(x), f(x*f(x)), f(x)**2) for x in points]

    baseline = transcript(honest)
    replay = transcript(counterfeit)
    assert baseline == replay
    assert all(lhs == rhs for _, _, lhs, rhs in replay)

    degree = 2 + len(roots)
    lhs_degree = degree*(degree+1)
    rhs_degree = 2*degree
    assert lhs_degree > rhs_degree
    witness = -1
    residual = counterfeit(witness*counterfeit(witness)) - counterfeit(witness)**2
    assert residual != 0

    print(f'Exact checks passed with identical evaluation transcripts: {len(points)}/{len(points)}')
    print(f'Counterfeit degree: {degree}; left and right identity degrees: {lhs_degree} versus {rhs_degree}')
    print(f'Exact residual at x={witness}: {residual}')


if __name__ == '__main__':
    main()
