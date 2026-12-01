from collections import deque
from itertools import product


def recoloring_stats(n, k):
    states = {colors for colors in product(range(k), repeat=n)
              if all(colors[i] != colors[i + 1] for i in range(n - 1))}
    neighbors = {colors: [] for colors in states}
    for colors in states:
        for i, old_color in enumerate(colors):
            for new_color in range(k):
                if new_color == old_color:
                    continue
                candidate = colors[:i] + (new_color,) + colors[i + 1:]
                if candidate in states:
                    neighbors[colors].append(candidate)

    component_sizes = []
    seen = set()
    max_finite_distance = 0
    for start in sorted(states):
        distances = {start: 0}
        queue = deque([start])
        while queue:
            current = queue.popleft()
            for neighbor in neighbors[current]:
                if neighbor not in distances:
                    distances[neighbor] = distances[current] + 1
                    queue.append(neighbor)
        if start not in seen:
            component_sizes.append(len(distances))
            seen.update(distances)
        max_finite_distance = max(max_finite_distance, max(distances.values()))

    return len(states), sum(map(len, neighbors.values())) // 2, sorted(component_sizes), max_finite_distance


for n in range(2, 7):
    for k in (2, 3):
        state_count, edge_count, sizes, finite_max = recoloring_stats(n, k)
        assert state_count == k * (k - 1) ** (n - 1)
        if k == 2:
            assert (edge_count, sizes, finite_max) == (0, [1, 1], 0)
        else:
            assert sizes == [state_count] and finite_max > 0
        diameter = str(finite_max) if len(sizes) == 1 else 'infinite (disconnected)'
        print(f'P{n}, d=1, k={k}: states={state_count}, edges={edge_count}, component sizes={sizes}, maximum reachable distance={finite_max}, diameter={diameter}')
