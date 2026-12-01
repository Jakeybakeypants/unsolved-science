from itertools import product


def exact_chromatic_number(vertex_count, edges):
    counts = []
    for color_count in range(1, vertex_count + 1):
        proper_count = sum(
            all(colors[u] != colors[v] for u, v in edges)
            for colors in product(range(color_count), repeat=vertex_count)
        )
        counts.append(proper_count)
        if proper_count:
            return color_count, tuple(counts)
    raise AssertionError('Every finite simple graph admits a coloring')


def graph_signature(vertex_count, edges):
    degrees = [0] * vertex_count
    for u, v in edges:
        degrees[u] += 1
        degrees[v] += 1
    return vertex_count, len(edges), tuple(sorted(degrees))


def main():
    vertex_count = 6
    cycle = ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (0, 5))
    triangles = ((0, 1), (1, 2), (0, 2), (3, 4), (4, 5), (3, 5))
    signature = graph_signature(vertex_count, cycle)
    assert signature == graph_signature(vertex_count, triangles)
    cycle_result = exact_chromatic_number(vertex_count, cycle)
    triangle_result = exact_chromatic_number(vertex_count, triangles)
    assert cycle_result == (2, (0, 2))
    assert triangle_result == (3, (0, 0, 36))
    print(f'Shared (vertex count, edge count, degree sequence): {signature}')
    print(f'6-cycle: chi = {cycle_result[0]}, proper coloring counts for k=1,2: {cycle_result[1]}')
    print(f'Two disjoint triangles: chi = {triangle_result[0]}, proper coloring counts for k=1,2,3: {triangle_result[1]}')
    print('Exact verification establishes each value for its supplied graph. A canonical target is required to establish relevance to FORM-20740.')


if __name__ == '__main__':
    main()
