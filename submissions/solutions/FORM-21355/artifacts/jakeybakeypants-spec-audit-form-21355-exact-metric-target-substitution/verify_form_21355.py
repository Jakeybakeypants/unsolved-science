from itertools import combinations


def main():
    vertices = (0, 1, 2)
    allowed_edges = tuple((u, v) for u in vertices for v in vertices if u != v)
    allowed = frozenset(allowed_edges)
    inputs = [
        frozenset(edges)
        for size in range(len(allowed_edges) + 1)
        for edges in combinations(allowed_edges, size)
    ]
    transformations = {
        'identity': lambda vertices, edges: (vertices, edges),
        'erase-all-edges': lambda vertices, edges: (vertices, frozenset()),
    }
    for name, transform in transformations.items():
        valid_and_same_nodes = preserved = lost_edges = 0
        for input_edges in inputs:
            output_vertices, output_edges = transform(vertices, input_edges)
            valid_and_same_nodes += output_vertices == vertices and output_edges <= allowed
            preserved += output_vertices == vertices and output_edges == input_edges
            lost_edges += len(input_edges - output_edges)
        print(f'{name}: exact validity and node preservation {valid_and_same_nodes}/{len(inputs)}; exact graph preservation {preserved}/{len(inputs)}; total edges lost {lost_edges}')
        assert valid_and_same_nodes == 64
        assert (preserved, lost_edges) == ((64, 0) if name == 'identity' else (1, 192))


if __name__ == '__main__':
    main()
