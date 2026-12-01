from itertools import product


def edges(n, h, wrap_x):
    horizontal = [(y*n+x, y*n+x+1) for y in range(h) for x in range(n-1)]
    vertical = [(y*n+x, ((y+1)%h)*n+x) for y in range(h) for x in range(n)]
    seam = [(y*n+n-1, y*n) for y in range(h)] if wrap_x else []
    return horizontal + vertical + seam


def proper_two_colorings(v, links):
    adj = [[] for _ in range(v)]
    for a, b in links:
        adj[a].append(b)
        adj[b].append(a)
    color = [-1]*v
    components = 0
    for start in range(v):
        if color[start] != -1:
            continue
        components += 1
        color[start] = 0
        stack = [start]
        while stack:
            a = stack.pop()
            for b in adj[a]:
                if color[b] == color[a]:
                    return 0
                if color[b] == -1:
                    color[b] = 1-color[a]
                    stack.append(b)
    return 2**components


def defects(spins, links):
    return sum(spins[a] == spins[b] for a, b in links)


for n in (3, 5, 11, 51, 201):
    h = n+1
    v = n*h
    cyl = edges(n, h, False)
    tor = edges(n, h, True)
    assert len(tor)-len(cyl) == h
    z_cyl = proper_two_colorings(v, cyl)
    z_tor = proper_two_colorings(v, tor)
    witness = [(x+y)%2 for y in range(h) for x in range(n)]
    assert defects(witness, cyl) == 0
    # Each of the h disjoint odd horizontal cycles forces at least one defect.
    # The checkerboard witness meets that lower bound on the torus.
    assert n%2 == 1 and h%2 == 0 and defects(witness, tor) == h
    assert (z_cyl, z_tor) == (2, 0)
    print(f'{n}x{h}: seam edges/site = 1/{n}; Z_cylinder(0) = {z_cyl}; Z_torus(0) = {z_tor}; torus minimum defects/site = 1/{n}')

n, h = 3, 4
links = edges(n, h, True)
counts = [0]*(len(links)+1)
for spins in product((0, 1), repeat=n*h):
    counts[defects(spins, links)] += 1
first = next(k for k, count in enumerate(counts) if count)
assert sum(counts) == 4096 and first == 4 and counts[first] == 6
print(f'Exhaustive 3x4 torus: {sum(counts)} assignments; first nonzero term is {counts[first]}*t^{first}, rather than a constant term.')
print('Along all odd widths: normalized log of Z(0) tends to 0 on the cylinder and is negative infinity on the torus.')
print('For any fixed 0 < t <= 1, t^h * Z_cylinder(t) <= Z_torus(t) <= Z_cylinder(t), so the pressure gap is at most log(1/t)/n.')
