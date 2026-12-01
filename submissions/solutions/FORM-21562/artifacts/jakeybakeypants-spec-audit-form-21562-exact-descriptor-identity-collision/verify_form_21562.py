from collections import deque
from itertools import combinations


def adjacency(branch):
    graph = [set() for _ in range(6)]
    edges = [(0, 1), (1, 2), (2, 3), (3, 4), (branch, 5)]
    for left, right in edges:
        graph[left].add(right)
        graph[right].add(left)
    return graph


def descriptor(graph):
    degrees = tuple(sorted(map(len, graph)))
    hydrogens = sum(4 - degree for degree in degrees)
    return len(graph), hydrogens, degrees


def distances_from(graph, source):
    distances = {source: 0}
    queue = deque([source])
    while queue:
        vertex = queue.popleft()
        for neighbor in graph[vertex]:
            if neighbor not in distances:
                distances[neighbor] = distances[vertex] + 1
                queue.append(neighbor)
    return distances


def distance_histogram(graph):
    histogram = [0] * len(graph)
    for left, right in combinations(range(len(graph)), 2):
        distance = distances_from(graph, left)[right]
        histogram[distance] += 1
    return tuple(histogram[1:])


def main():
    first = adjacency(1)
    second = adjacency(2)
    first_descriptor = descriptor(first)
    second_descriptor = descriptor(second)
    squared_error = sum((a - b) ** 2 for a, b in zip(
        first_descriptor[:2] + first_descriptor[2],
        second_descriptor[:2] + second_descriptor[2],
    ))
    first_histogram = distance_histogram(first)
    second_histogram = distance_histogram(second)
    assert first_descriptor == second_descriptor == (6, 14, (1, 1, 1, 2, 2, 3))
    assert squared_error == 0
    assert sum(first_histogram) == sum(second_histogram) == 15
    assert (first_histogram[3], second_histogram[3]) == (2, 1)
    print(f'Exact descriptor for both isomers: {first_descriptor}')
    print(f'Exact descriptor squared error: {squared_error}')
    print(f'2-methylpentane pair counts at distances 1 through 5: {first_histogram}')
    print(f'3-methylpentane pair counts at distances 1 through 5: {second_histogram}')
    print('Distance-4 pair counts differ, so the carbon graphs are nonisomorphic.')


if __name__ == '__main__':
    main()
