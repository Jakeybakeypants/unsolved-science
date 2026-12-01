from itertools import product


def path_closed_neighborhoods(order):
    return tuple(
        tuple(range(max(0, vertex - 1), min(order, vertex + 2)))
        for vertex in range(order)
    )


def is_quorum_coloring(neighborhoods, colors):
    for vertex, neighbors in enumerate(neighborhoods):
        same_color = sum(colors[neighbor] == colors[vertex] for neighbor in neighbors)
        if 2 * same_color < len(neighbors):
            return False
    return True


def exhaustive_maximum(neighborhoods):
    order = len(neighborhoods)
    return max(
        len(set(colors))
        for colors in product(range(order), repeat=order)
        if is_quorum_coloring(neighborhoods, colors)
    )


def demonstrate(order):
    neighborhoods = path_closed_neighborhoods(order)
    one_color = (0,) * order
    adjacent_pairs = tuple(vertex // 2 for vertex in range(order))
    assert is_quorum_coloring(neighborhoods, one_color)
    assert is_quorum_coloring(neighborhoods, adjacent_pairs)

    # Every closed neighborhood has size at least two. A singleton color
    # class is excluded on this path because every vertex also needs a
    # same-color neighbor. The check below verifies the latter condition.
    assert all(2 < len(neighbors) for neighbors in neighborhoods[1:-1])
    # An endpoint can be a singleton since its closed neighborhood has
    # size two. Only the two endpoints can be singleton color classes.
    singleton_limit = sum(len(neighbors) <= 2 for neighbors in neighborhoods)
    upper_bound = (order + singleton_limit) // 2

    endpoints_and_pairs = tuple((vertex + 1) // 2 for vertex in range(order))
    assert is_quorum_coloring(neighborhoods, endpoints_and_pairs)
    optimum = len(set(endpoints_and_pairs))
    assert optimum == upper_bound
    if order <= 6:
        assert exhaustive_maximum(neighborhoods) == optimum

    print(f'P{order}: exact quorum check passes with {len(set(one_color))} color')
    print(f'P{order}: exact quorum check also passes with {optimum} colors, matching the upper bound')
    print(f'P{order}: reporting the feasible one-color count as optimal understates the optimum by {optimum - 1}')


if __name__ == '__main__':
    for order in (4, 6, 64):
        demonstrate(order)
