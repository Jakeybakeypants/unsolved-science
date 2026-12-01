def population_trace(cells):
    return tuple(len(set(cells[:step])) for step in range(len(cells) + 1))


def projections(cells):
    rows = tuple(sum(row == index for row, col in cells) for index in range(3))
    cols = tuple(sum(col == index for row, col in cells) for index in range(3))
    return rows, cols


def component_sizes(cells):
    unseen = set(cells)
    sizes = []
    while unseen:
        frontier = [unseen.pop()]
        size = 0
        while frontier:
            row, col = frontier.pop()
            size += 1
            for neighbor in ((row - 1, col), (row + 1, col), (row, col - 1), (row, col + 1)):
                if neighbor in unseen:
                    unseen.remove(neighbor)
                    frontier.append(neighbor)
        sizes.append(size)
    return sorted(sizes, reverse=True)


connected = [(0, 1), (1, 1), (1, 2), (2, 2), (0, 0)]
fragmented = [(0, 1), (1, 1), (1, 2), (0, 2), (2, 0)]
trace = population_trace(connected)
profile = projections(connected)
assert trace == population_trace(fragmented) == (0, 1, 2, 3, 4, 5)
assert profile == projections(fragmented) == ((2, 2, 1), (1, 2, 2))
assert len(set(connected) ^ set(fragmented)) == 4
assert component_sizes(connected) == [5]
assert component_sizes(fragmented) == [4, 1]
print(f'Identical population traces: {trace}')
print(f'Identical terminal row and column totals: {profile}')
print('Terminal Hamming distance across nine grid sites: 4')
print(f'Terminal four-neighbor component sizes: {component_sizes(connected)} versus {component_sizes(fragmented)}')
