from itertools import combinations


def adjacency(size, edges):
    result = [set() for _ in range(size)]
    for u, v in edges:
        result[u].add(v)
        result[v].add(u)
    return result


def admits_homomorphism(source, target):
    order = sorted(range(len(source)), key=lambda v: -len(source[v]))
    assigned = [-1] * len(source)

    def search(index):
        if index == len(order):
            return True
        v = order[index]
        for color in range(len(target)):
            if all(assigned[u] < 0 or assigned[u] in target[color] for u in source[v]):
                assigned[v] = color
                if search(index + 1):
                    return True
                assigned[v] = -1
        return False

    return search(0)


def cycle_edges(size):
    return [(v, (v + 1) % size) for v in range(size)]


def main():
    cutoff = 5
    size = 7
    odd_target = adjacency(size, cycle_edges(size))
    even_target = adjacency(size, cycle_edges(size - 1) + [(0, size - 1)])
    assert sum(map(len, odd_target)) == sum(map(len, even_target)) == 2 * size
    checked = disagreements = common_yes = 0
    for n in range(cutoff + 1):
        pairs = list(combinations(range(n), 2))
        for mask in range(1 << len(pairs)):
            source = adjacency(n, (edge for i, edge in enumerate(pairs) if mask & (1 << i)))
            odd = admits_homomorphism(source, odd_target)
            even = admits_homomorphism(source, even_target)
            checked += 1
            disagreements += odd != even
            common_yes += odd and even
    witness = adjacency(size, cycle_edges(size))
    odd_answer = admits_homomorphism(witness, odd_target)
    even_answer = admits_homomorphism(witness, even_target)
    assert checked == 1100 and disagreements == 0
    assert odd_answer and not even_answer
    print(f'Both targets have {size} vertices and {size} edges in one symmetric binary relation.')
    print(f'All {checked} labeled simple graphs with at most {cutoff} vertices: {disagreements} disagreements, {common_yes} common YES answers.')
    print(f'Separating instance C{size}: odd-cycle target={odd_answer}, bipartite target={even_answer}.')
    print('Complexity: bipartite target is equivalent to 2-colorability; odd-cycle target is NP-complete by the Hell-Nesetril theorem.')


if __name__ == '__main__':
    main()
