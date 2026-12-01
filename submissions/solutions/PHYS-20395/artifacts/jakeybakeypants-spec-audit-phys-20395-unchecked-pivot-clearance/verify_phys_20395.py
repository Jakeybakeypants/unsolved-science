from collections import deque

ANCHOR = (2, 2)
START = (1, 2)
GOAL = (2, 3)
POSES = (START, GOAL, (3, 2), (2, 1))
WORKSPACE = {(x, y) for x in range(5) for y in range(5)}
CLAIMED_PATH = (START, GOAL)


def pose_graph(blocked):
    free = WORKSPACE - blocked
    assert ANCHOR in free and set(POSES) <= free
    graph = {pose: set() for pose in POSES}
    for source in POSES:
        for target in POSES:
            if sum(abs(a - b) for a, b in zip(source, target)) != 2:
                continue
            if source[0] == target[0] or source[1] == target[1]:
                continue
            # The lattice pivot rule reserves the corner of the swept cell quadrant.
            corner = tuple(a + b - c for a, b, c in zip(source, target, ANCHOR))
            if corner in free:
                graph[source].add(target)
    return graph


def distances_from_start(graph):
    distances = {START: 0}
    queue = deque([START])
    while queue:
        source = queue.popleft()
        for target in graph[source]:
            if target in distances:
                continue
            distances[target] = distances[source] + 1
            queue.append(target)
    return distances


def main():
    cases = (
        ('clear workspace', set(), 1, 4, 4, True),
        ('one blocked corner', {(1, 3)}, 3, 3, 4, False),
        ('two blocked corners', {(1, 3), (1, 1)}, None, 2, 1, False),
    )
    print(f'Fixed anchor={ANCHOR}, start={START}, goal={GOAL}')
    for label, blocked, expected_distance, expected_edges, expected_reachable, expected_valid in cases:
        graph = pose_graph(blocked)
        assert set(graph) == set(POSES)
        distances = distances_from_start(graph)
        distance = distances.get(GOAL)
        edges = sum(len(neighbors) for neighbors in graph.values()) // 2
        path_valid = all(target in graph[source] for source, target in zip(CLAIMED_PATH, CLAIMED_PATH[1:]))
        assert (distance, edges, len(distances), path_valid) == (expected_distance, expected_edges, expected_reachable, expected_valid)
        result = 'unreachable' if distance is None else str(distance)
        print(f'{label}: valid poses={len(graph)}, pivot edges={edges}, reachable poses={len(distances)}, minimum pivots={result}, claimed one-pivot path valid={path_valid}')


if __name__ == '__main__':
    main()
