from itertools import combinations


def verify_all_binary_colorings(n):
    masks = set()
    for a, b, c in combinations(range(1, n + 1), 3):
        # x = (c, b, a), y = (c-b, b-a).
        witness = 0
        for value in (c, b, a, c - b, b - a):
            witness |= 1 << (value - 1)
        masks.add(witness)
    witnesses = sorted(masks, key=lambda w: (w.bit_count(), w))
    checked = 0
    for coloring in range(0, 1 << n, 2):
        # Color swapping covers the cases where the bit for 1 is set.
        for witness in witnesses:
            intersection = coloring & witness
            if intersection == 0 or intersection == witness:
                break
        else:
            raise AssertionError(f'Countercoloring: {coloring}')
        checked += 1
    print(f'Depth 2: exact PASS for all {2 * checked} binary colorings of [1, {n}]')


def finite_prefix_witness(depth, colors, color):
    # Greedily construct pivots with monochromatic edges to all later vertices.
    pivots_needed = colors * depth + 1
    size = 1
    for _ in range(pivots_needed):
        size = 1 + colors * size
    remaining = range(size)
    pivots = [[] for _ in range(colors)]
    for _ in range(pivots_needed):
        pivot = remaining[0]
        buckets = [[] for _ in range(colors)]
        for vertex in remaining[1:]:
            buckets[color(vertex - pivot)].append(vertex)
        label = max(range(colors), key=lambda j: len(buckets[j]))
        pivots[label].append(pivot)
        remaining = buckets[label]
    label = max(range(colors), key=lambda j: len(pivots[j]))
    clique = pivots[label][:depth + 1] + [remaining[0]]
    assert len(clique) == depth + 2
    assert all(color(b - a) == label for a, b in combinations(clique, 2))
    x = [vertex - clique[0] for vertex in reversed(clique[1:])]
    y = [a - b for a, b in zip(x, x[1:])]
    assert len(y) == depth and all(0 < v < size for v in x + y)
    assert all(color(v) == label for v in x + y)
    assert all(x[i] - x[i + 1] == y[i] for i in range(depth))
    # Any witness with this same x[0] fails to extend to x[0] rows.
    extension_depth = x[0]
    required_x0 = extension_depth + 1
    assert required_x0 > x[0]
    print(f'Depth {depth}, {colors} colors: exact witness inside [1, {size - 1}]; '
          f'x[0]={x[0]}, but depth {extension_depth} requires x[0]>={required_x0}')


if __name__ == '__main__':
    verify_all_binary_colorings(17)
    finite_prefix_witness(5, 2, lambda x: x.bit_count() % 2)
    finite_prefix_witness(3, 3, lambda x: (x ^ (x >> 2)).bit_count() % 3)
    print('Full system: FAIL even with one color. Telescoping gives x[0] >= k + 1 '
          'at every depth k, which is impossible for a fixed positive integer x[0].')
