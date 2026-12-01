from itertools import product

SUPPLY = (2, 2, 0, 0)
DEMAND = (0, 0, 2, 2)
GROUPED = ((0, 1), (1, 2), (2, 3), (3, 0))
ALTERNATING = ((0, 2), (2, 1), (1, 3), (3, 0))


def degrees(edges):
    return tuple(sum(node in edge for edge in edges) for node in range(4))


def max_integer_delivery(edges):
    best = 0
    for flows in product((-1, 0, 1), repeat=len(edges)):
        net_outflow = [0] * 4
        for (left, right), flow in zip(edges, flows):
            net_outflow[left] += flow
            net_outflow[right] -= flow
        if all(-demand <= net <= supply for net, supply, demand in zip(net_outflow, SUPPLY, DEMAND)):
            delivered = sum(-net_outflow[node] for node in range(4) if DEMAND[node])
            best = max(best, delivered)
    return best


def supplier_cut_capacity(edges):
    return sum(bool(SUPPLY[left]) != bool(SUPPLY[right]) for left, right in edges)


pooled_delivery = min(sum(SUPPLY), sum(DEMAND))
assert degrees(GROUPED) == degrees(ALTERNATING) == (2, 2, 2, 2)
for name, edges, expected in (('grouped', GROUPED, 2), ('alternating', ALTERNATING, 4)):
    delivery = max_integer_delivery(edges)
    cut = supplier_cut_capacity(edges)
    assert delivery == cut == expected
    print(f'{name}: exact pooled optimum={pooled_delivery}, topology-constrained optimum={delivery}, supplier cut={cut}, pooled overstatement={pooled_delivery - delivery}')

assert pooled_delivery == 4
print('A score of 4 is exact for pooling on both connected cycles, but exceeds the grouped cycle cut by 2 units (100% of its feasible optimum). The cut bounds fractional flows as well.')
