from itertools import product


def triangle_constraints(labels):
    a, b, c = labels
    return a + b, b + c, c + a, a + b + c


def main():
    # Sum the vertex labels on each closed walk before its final vertex.
    # On a triangle, the three edge backtracks and one circuit suffice.
    # Backtrack constraints give b = c = -a. The circuit gives a = 0.
    # This convention forces zero over every group, so instead test the
    # distinct edge-label balance predicate below.
    edge_count = 8
    # An undirected edge contributes the same label in each direction.
    # Each backtrack tests twice its edge label. On a tree every closed
    # walk uses each edge an even number of times, by the edge-cut property.
    modular_solutions = [
        labels for labels in product(range(2), repeat=edge_count)
        if all((2 * label) % 2 == 0 for label in labels)
    ]
    # Over the integers, twice a label is zero exactly when the label is zero.
    integer_count = 1
    witness = (1,) + (0,) * (edge_count - 1)
    assert witness in modular_solutions
    assert 2 * witness[0] == 2
    assert len(modular_solutions) == 256
    print(f'Nine-vertex path, exact balanced edge labelings over Z/2Z: {len(modular_solutions)}')
    print(f'Nine-vertex path, exact balanced edge labelings over Z: {integer_count}')
    print(f'Witness first-edge backtrack: mod 2 sum = {(2 * witness[0]) % 2}, integer sum = {2 * witness[0]}')


if __name__ == '__main__':
    main()
