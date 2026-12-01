from itertools import permutations


def adjacency(n, edges):
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    return adj


def tree_key(n, edges):
    adj = adjacency(n, edges)

    def rooted(v, parent):
        return '(' + ''.join(sorted(rooted(w, v) for w in adj[v] if w != parent)) + ')'

    return min(rooted(v, -1) for v in range(n))


def labeling_counts(n, edges):
    adj = adjacency(n, edges)
    sides = ([], [])
    stack = [(0, -1, 0)]
    while stack:
        v, parent, side = stack.pop()
        sides[side].append(v)
        stack.extend((w, v, 1 - side) for w in adj[v] if w != parent)
    a, b = sides
    target = set(range(1, n))
    graceful = alpha = 0
    witness = None
    for labels in permutations(range(n)):
        if {abs(labels[u] - labels[v]) for u, v in edges} != target:
            continue
        graceful += 1
        if witness is None:
            witness = labels
        if (max(labels[v] for v in a) < min(labels[v] for v in b)
                or max(labels[v] for v in b) < min(labels[v] for v in a)):
            alpha += 1
    return graceful, alpha, witness


def main():
    level = [()]
    totals = []
    passed = 0
    for n in range(2, 7):
        next_level = {}
        for tree in level:
            for parent in range(n - 1):
                larger = tree + ((parent, n - 1),)
                next_level[tree_key(n, larger)] = larger
        level = list(next_level.values())
        totals.append(len(level))
        count = sum(labeling_counts(n, tree)[1] > 0 for tree in level)
        print(f'n={n}: {count}/{len(level)} tree classes admit an alpha-labeling')
        passed += count
    assert totals == [1, 1, 2, 3, 6]
    assert passed == sum(totals) == 13

    claw = ((0, 1), (0, 2), (0, 3), (1, 4), (2, 5), (3, 6))
    graceful, alpha, witness = labeling_counts(7, claw)
    differences = sorted(abs(witness[u] - witness[v]) for u, v in claw)
    assert graceful > 0 and alpha == 0
    assert differences == list(range(1, 7))
    print(f'Subdivided claw: 5040 bijections, {graceful} graceful, {alpha} alpha')
    print(f'Graceful witness: {witness}; edge differences: {differences}')
    print('Exact bounded alpha benchmark: 13/13; universal alpha claim: false')
    print('Same seven-vertex instance: graceful existence true, alpha existence false')


if __name__ == '__main__':
    main()
