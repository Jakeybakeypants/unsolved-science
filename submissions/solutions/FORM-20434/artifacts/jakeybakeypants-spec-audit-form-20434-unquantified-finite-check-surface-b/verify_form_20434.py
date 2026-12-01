from collections import deque


def girth(adj):
    best = 10**9
    for s in adj:
        dist = {s: 0}
        par = {s: None}
        q = deque([s])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1
                    par[v] = u
                    q.append(v)
                elif par[u] != v:
                    best = min(best, dist[u] + dist[v] + 1)
    return best


def prism(k):
    adj = {}
    for i in range(k):
        for s in (0, 1):
            adj[(i, s)] = {((i + 1) % k, s), ((i - 1) % k, s), (i, 1 - s)}
    return adj


def gp(n, k):
    adj = {}
    for i in range(n):
        adj[('o', i)] = {('o', (i + 1) % n), ('o', (i - 1) % n), ('i', i)}
        adj[('i', i)] = {('o', i), ('i', (i + k) % n), ('i', (i - k) % n)}
    return adj


def honeycomb_torus(a, b):
    rot = {}
    for i in range(a):
        for j in range(b):
            rot[('w', i, j)] = [('b', i, j), ('b', (i - 1) % a, j), ('b', i, (j - 1) % b)]
            rot[('b', i, j)] = [('w', (i + 1) % a, j), ('w', i, (j + 1) % b), ('w', i, j)]
    return rot


def euler_char(rot):
    V = len(rot)
    darts = [(u, v) for u in rot for v in rot[u]]
    E = len(darts) // 2
    seen = set()
    faces = []
    for d in darts:
        if d in seen:
            continue
        L = 0
        cur = d
        while cur not in seen:
            seen.add(cur)
            L += 1
            u, v = cur
            r = rot[v]
            w = r[(r.index(u) + 1) % len(r)]
            cur = (v, w)
        faces.append(L)
    return V, E, len(faces), V - E + len(faces), set(faces)


CLAIM = 5  # 'every min-degree>=3 graph embedded on a surface has a cycle of length <= 5'

print('Claim C: every embedded graph with min degree >= 3 has a cycle of length <= %d' % CLAIM)
print()
planar = [('prism%d' % k, prism(k)) for k in range(3, 13)] + [('dodecahedron GP(10,2)', gp(10, 2))]
all_ok = True
for name, g in planar:
    gi = girth(g)
    ok = gi <= CLAIM
    all_ok &= ok
    print('  planar %-22s n=%3d girth=%d  C holds: %s' % (name, len(g), gi, ok))
print('\nExact finite check (planar family) -> C verified on all instances:', all_ok)

print()
bad = 0
for a in range(3, 9):
    for b in range(3, 9):
        rot = honeycomb_torus(a, b)
        V, E, F, chi, fl = euler_char(rot)
        adj = {u: set(v) for u, v in rot.items()}
        gi = girth(adj)
        mind = min(len(x) for x in adj.values())
        assert chi == 0 and fl == {6}, (a, b, chi, fl)
        assert mind == 3 and gi == 6
        bad += 1
        if a == b and a in (3, 5, 8):
            print('  torus honeycomb %dx%d: V=%d E=%d F=%d chi=%d faces=%s mindeg=%d girth=%d -> C FALSE' % (a, b, V, E, F, chi, sorted(fl), mind, gi))
print('\nToroidal counterexamples to C found (all with chi=0, girth 6):', bad)
print('Same exact verifier, same zero-approximation arithmetic: planar-only instance set says TRUE; torus set says FALSE.')
print('=> verdict of tier1/exact_numeric_verifier depends entirely on the unstated quantifier (surface, instance family, cycle structure); the catalog entry fixes none.')
assert all_ok and bad == 36
