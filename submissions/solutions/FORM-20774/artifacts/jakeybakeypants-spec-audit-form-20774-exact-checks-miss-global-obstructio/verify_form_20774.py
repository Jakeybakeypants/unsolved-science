def graph_closure(vertex_count, edges, scope, selected):
    parent = list(range(vertex_count))

    def root(v):
        while parent[v] != v:
            v = parent[v]
        return v

    for i, (u, v) in enumerate(edges):
        if selected & (1 << i):
            parent[root(u)] = root(v)

    result = 0
    for i, (u, v) in enumerate(edges):
        bit = 1 << i
        if scope & bit and root(u) == root(v):
            result |= bit
    return result


def main():
    n = 12
    edges = tuple((i, (i + 1) % n) for i in range(n))
    family = tuple(frozenset(edge) for edge in edges)
    assert all(len(edge) == 2 for edge in family)
    assert all(len(a & b) <= 1 for i, a in enumerate(family) for b in family[i + 1:])
    full = (1 << n) - 1
    checks = 0
    for omitted in range(n):
        scope = full ^ (1 << omitted)
        selected = scope
        while True:
            assert graph_closure(n, edges, scope, selected) == selected
            checks += 1
            if selected == 0:
                break
            selected = (selected - 1) & scope

    def close(mask):
        return graph_closure(n, edges, full, mask)

    a, b, c = 1, 2, full ^ 3
    assert all(close(x) == x for x in (a, b, c))
    lhs = a & close(b | c)
    rhs = close((a & b) | (a & c))
    assert (lhs, rhs) == (1, 0)
    print(f'Linear Sperner family: {n} edges')
    print(f'Exact fixed-point checks passed: {checks}')
    print(f'Boolean one-edge deletions: {n}/{n}; all {full} proper restrictions are therefore Boolean')
    print(f'Full lattice distributivity fails: left mask {lhs}, right mask {rhs}')


if __name__ == '__main__':
    main()
