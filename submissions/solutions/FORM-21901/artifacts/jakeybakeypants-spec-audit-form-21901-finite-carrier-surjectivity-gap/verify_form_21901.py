from fractions import Fraction


def main():
    radius = 32
    step = 8
    samples = {Fraction(i, step) for i in range(-radius * step, radius * step + 1)}
    graph = {(x, Fraction(0)) for x in samples}
    scale = Fraction(3, 7)
    target = Fraction(radius + 1)

    # Use the usual real Hilbert-space specialization of the Minty condition.
    # Compare the full zero graph on R with the zero graph restricted to [-32, 32].
    # Both graphs give precisely the same restriction to the sampled base points.
    for x in samples:
        assert -radius <= x <= radius
    monotone_pairs = sum((x - y) * (u - v) >= 0 for x, u in graph for y, v in graph)
    image = {x + scale * u for x, u in graph}
    assert monotone_pairs == len(graph) ** 2
    assert image == samples

    # The exact image of the restricted operator is its closed domain interval,
    # since x + scale * 0 = x everywhere on that interval.
    assert target > radius
    full_preimage = target
    assert full_preimage + scale * 0 == target
    # Adding (target, 0) preserves monotonicity against every pair in the
    # restricted graph, because all second coordinates are zero.
    assert (target, Fraction(0)) not in graph
    assert (target - radius) * (0 - 0) == 0

    print(f'Exact monotonicity tests passed: {monotone_pairs}/{len(graph) ** 2}')
    print(f'Exact sampled target coverage: {len(image & samples)}/{len(samples)}')
    print(f'Ambient target {target}: full graph has preimage {full_preimage}; restricted graph image ends at {radius}')
    print(f'The restricted graph also has a monotone extension by the pair ({target}, 0)')


if __name__ == '__main__':
    main()
