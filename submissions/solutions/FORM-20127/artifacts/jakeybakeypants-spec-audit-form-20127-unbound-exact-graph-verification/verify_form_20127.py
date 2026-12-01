from itertools import combinations, permutations


def edges_from_chord_word(word):
    endpoints = {}
    for position, vertex in enumerate(word):
        endpoints.setdefault(vertex, []).append(position)
    return {
        (u, v)
        for u, v in combinations(sorted(endpoints), 2)
        if sum(endpoints[u][0] < p < endpoints[u][1] for p in endpoints[v]) == 1
    }


def main():
    rim = set(range(5))
    hub = 5
    rim_edges = {(0, 1), (1, 2), (2, 3), (3, 4), (0, 4)}
    wheel_edges = rim_edges | {(v, hub) for v in rim}

    # Closed arcs run clockwise from center minus 3 to center plus 3
    # on a circle of circumference 20. Integral endpoints ensure that
    # every nonempty intersection contains an integer point.
    arcs = {v: {(4 * v + offset) % 20 for offset in range(-3, 4)} for v in rim}
    arcs[hub] = set(range(19))  # Proper closed arc from coordinate 0 to 18.
    arc_edges = {(u, v) for u, v in combinations(range(6), 2) if arcs[u] & arcs[v]}
    assert arc_edges == wheel_edges

    # Any chord meeting the hub has one endpoint on each side of it.
    # Reading clockwise from a hub endpoint gives two permutation blocks.
    orders = list(permutations(range(5)))
    matches = sum(
        edges_from_chord_word((hub,) + first + (hub,) + second) == wheel_edges
        for first in orders for second in orders
    )
    assert matches == 0

    # Every proper induced subgraph is a circle graph if every single
    # vertex deletion is a circle graph. Delete chord endpoints to see why.
    cycle_word = (0, 4, 1, 0, 2, 1, 3, 2, 4, 3)
    assert edges_from_chord_word(cycle_word) == rim_edges
    path_vertices = (0, 1, 2, 3)
    path_with_hub = {(0, 1), (1, 2), (2, 3)} | {(v, hub) for v in path_vertices}
    deletion_word = next(
        (hub,) + first + (hub,) + second
        for first in permutations(path_vertices)
        for second in permutations(path_vertices)
        if edges_from_chord_word((hub,) + first + (hub,) + second) == path_with_hub
    )
    for deleted in rim:
        rotation = deleted + 1
        rotated_word = tuple(hub if v == hub else (v + rotation) % 5 for v in deletion_word)
        assert edges_from_chord_word(rotated_word) == {edge for edge in wheel_edges if deleted not in edge}

    print(f'Exact circular-arc certificate: {len(arc_edges)} of {len(wheel_edges)} wheel edges, 0 extra edges.')
    print(f'Exact circle-graph enumeration: {matches} matches among {len(orders) ** 2} endpoint-order pairs.')
    print('Exact local check: 6 of 6 single-vertex deletions are circle graphs.')
    print('For this wheel, the circle-graph test through five-vertex induced subgraphs gives a false positive.')


if __name__ == '__main__':
    main()
