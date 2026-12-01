from itertools import combinations, product


def plane(prime):
    representatives = []
    for triple in product(range(prime), repeat=3):
        first = next((coordinate for coordinate in triple if coordinate), 0)
        if first == 1:
            representatives.append(triple)
    lines = []
    for coefficients in representatives:
        lines.append(set(
            index for index, point in enumerate(representatives)
            if sum(a * b for a, b in zip(coefficients, point)) % prime == 0
        ))
    assert len(representatives) == len(lines) == prime * prime + prime + 1
    assert all(len(line) == prime + 1 for line in lines)
    assert all(len(a & b) == 1 for a, b in combinations(lines, 2))
    return representatives, lines


def count_hyperovals(prime):
    points, lines = plane(prime)
    candidates = 0
    witnesses = 0
    for selection in combinations(range(len(points)), prime + 2):
        candidates += 1
        selected_points = set(selection)
        if all(len(selected_points & line) <= 2 for line in lines):
            witnesses += 1
    print(f'PG(2,{prime}), points={len(points)}, lines={len(lines)}, '
          f'candidates={candidates}, hyperovals={witnesses}')
    return candidates, witnesses


if __name__ == '__main__':
    assert count_hyperovals(2) == (35, 7)
    assert count_hyperovals(3) == (1287, 0)
    print('Exact enumeration gives opposite answers to the same existence predicate when the field order changes.')
