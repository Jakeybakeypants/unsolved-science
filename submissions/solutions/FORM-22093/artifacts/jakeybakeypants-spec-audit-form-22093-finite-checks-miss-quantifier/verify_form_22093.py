from math import comb


def is_middle_vertex(n, v):
    return 0 <= v < (1 << (2 * n + 1)) and v.bit_count() in (n, n + 1)


def find_cycle(n):
    width = 2 * n + 1
    vertices = {v for v in range(1 << width) if is_middle_vertex(n, v)}
    start = min(vertices)
    path = [start]
    seen = {start}

    def search(v):
        if len(path) == len(vertices):
            return (v ^ start).bit_count() == 1
        for bit in range(width):
            w = v ^ (1 << bit)
            if w in vertices and w not in seen:
                seen.add(w)
                path.append(w)
                if search(w):
                    return True
                path.pop()
                seen.remove(w)
        return False

    assert search(start)
    return tuple(path)


certificates = {n: find_cycle(n) for n in (1, 2)}


def candidate(n):
    if n in certificates:
        return certificates[n]
    mask = sum(1 << (2 * j + 1) for j in range(2, n))
    return tuple(v | mask for v in certificates[2])


def check(n, cycle):
    expected = 2 * comb(2 * n + 1, n)
    local = (len(cycle) >= 3 and len(set(cycle)) == len(cycle)
             and all(is_middle_vertex(n, v) for v in cycle)
             and all((u ^ v).bit_count() == 1
                     for u, v in zip(cycle, cycle[1:] + cycle[:1])))
    return local, local and len(cycle) == expected, expected


results = {}
for n in (1, 2, 3, 4):
    cycle = candidate(n)
    local, exact, expected = check(n, cycle)
    results[n] = exact
    assert local
    print(f'n={n}: valid simple cycle={local}; coverage={len(cycle)}/{expected}; omitted={expected - len(cycle)}; exact Hamiltonicity={exact}')

assert all(results[n] for n in (1, 2))
assert not results[3] and not results[4]
print('Exact bounded check: 2/2 fixtures passed. Universal construction claim: refuted at n=3.')
