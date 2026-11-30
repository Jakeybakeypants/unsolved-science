#!/usr/bin/env python3
"""Zero-temperature Glauber quench of the 2D nearest-neighbour Ising ferromagnet.

Dynamics (Newman & Stein, cond-mat/9911353, Sec. 1): every site carries a rate-1
Poisson clock; when it rings the spin flips with probability 1 if the flip lowers
the energy, 1/2 if it leaves the energy unchanged, 0 if it raises it.  Simulated
rejection-free (continuous time): only flippable spins are kept in two lists.
Initial state: i.i.d. symmetric Bernoulli spins (T = infinity, deep quench).

For every run we record the topology of the domain mosaic at checkpoints
t = c * L^2 and at the end of the run (frozen, or t_end = T_END * L^2 = 1.5 L^2):
  periodic BC: winding vector of the spanning domains ->
     'ground' (all spins equal), 'cross' (a domain wraps in two independent
     directions: goes to the ground state), 'stripe' ((1,0)/(0,1) winding),
     'diag' ((1,+-1) winding), 'other' (any other primitive (a,b))
  free BC: 'ground', 'cross' (a domain spans both ways), 'stripe' (spans one
     way only), 'none' (no spanning domain; impossible by duality, a check)
"""
import json, math, sys, time
import numpy as np
from numba import njit

T_END = 1.5                     # stop at t = 1.5 L^2 if not frozen
CHECK = np.array([0.05, 0.25, 1.0])   # checkpoints in units of L^2
CODES = ['ground', 'cross', 'stripe', 'diag', 'other', 'none']


@njit(cache=True)
def nbr(i, k, L, per):
    x = i % L; y = i // L
    if k == 0: x += 1
    elif k == 1: x -= 1
    elif k == 2: y += 1
    else: y -= 1
    if per:
        x %= L; y %= L
    elif x < 0 or x >= L or y < 0 or y >= L:
        return -1
    return y * L + x


@njit(cache=True)
def klass(s, i, L, per):
    h = 0
    for k in range(4):
        j = nbr(i, k, L, per)
        if j >= 0:
            h += s[j]
    e = s[i] * h
    if e < 0: return 1          # flip lowers energy: rate 1
    if e == 0: return 0         # zero-energy flip: rate 1/2
    return -1


@njit(cache=True)
def setclass(i, c, cls, pos, lst, cnt):
    old = cls[i]
    if old == c:
        return
    if old >= 0:                # remove from old list
        p = pos[i]; last = lst[old, cnt[old] - 1]
        lst[old, p] = last; pos[last] = p; cnt[old] -= 1
    if c >= 0:
        lst[c, cnt[c]] = i; pos[i] = cnt[c]; cnt[c] += 1
    cls[i] = c


@njit(cache=True)
def gcd(a, b):
    a = abs(a); b = abs(b)
    while b:
        a, b = b, a % b
    return a


@njit(cache=True)
def topology(s, L, per):
    """Return code index into CODES."""
    N = L * L
    m = 0
    for i in range(N): m += s[i]
    if abs(m) == N: return 0
    lab = -np.ones(N, np.int64); ux = np.zeros(N, np.int64); uy = np.zeros(N, np.int64)
    stack = np.empty(N, np.int64)
    best = 5                    # 'none' until a spanning domain is found
    dxs = np.array([1, -1, 0, 0]); dys = np.array([0, 0, 1, -1])
    for st in range(N):
        if lab[st] >= 0: continue
        lab[st] = st; ux[st] = st % L; uy[st] = st // L
        top = 0; stack[0] = st; top = 1
        v1x = 0; v1y = 0; cross = False
        t0 = False; t1 = False; l0 = False; l1 = False
        while top > 0:
            top -= 1; i = stack[top]
            x = i % L; y = i // L
            if y == 0: t0 = True
            if y == L - 1: t1 = True
            if x == 0: l0 = True
            if x == L - 1: l1 = True
            for k in range(4):
                j = nbr(i, k, L, per)
                if j < 0 or s[j] != s[i]: continue
                ex = ux[i] + dxs[k]; ey = uy[i] + dys[k]
                if lab[j] < 0:
                    lab[j] = st; ux[j] = ex; uy[j] = ey
                    stack[top] = j; top += 1
                elif per:
                    wx = (ex - ux[j]) // L; wy = (ey - uy[j]) // L
                    if wx != 0 or wy != 0:
                        if v1x == 0 and v1y == 0:
                            v1x = wx; v1y = wy
                        elif v1x * wy - v1y * wx != 0:
                            cross = True
        if per:
            if cross: return 1
            if v1x != 0 or v1y != 0:
                g = gcd(v1x, v1y); a = abs(v1x // g); b = abs(v1y // g)
                if (a == 1 and b == 0) or (a == 0 and b == 1): c = 2
                elif a == 1 and b == 1: c = 3
                else: c = 4
                best = c
        else:
            v = t0 and t1; h = l0 and l1
            if v and h: return 1
            if v or h: best = 2
    return best


@njit(cache=True)
def run(L, per, seed, check, t_end):
    np.random.seed(seed)
    N = L * L
    s = np.where(np.random.random(N) < 0.5, 1, -1).astype(np.int64)
    cls = -np.ones(N, np.int64); pos = np.zeros(N, np.int64)
    lst = np.zeros((2, N), np.int64); cnt = np.zeros(2, np.int64)
    for i in range(N):
        setclass(i, klass(s, i, L, per), cls, pos, lst, cnt)
    nc = check.shape[0]
    topo = np.full(nc + 1, -1, np.int64)
    t = 0.0; ci = 0; flips = 0
    T = t_end * L * L
    frozen = False
    while True:
        R = cnt[1] + 0.5 * cnt[0]
        if R == 0:
            frozen = True; break
        dt = -math.log(1.0 - np.random.random()) / R
        while ci < nc and t + dt > check[ci] * L * L:
            topo[ci] = topology(s, L, per); ci += 1
        if t + dt > T:
            t = T; break
        t += dt
        if np.random.random() * R < cnt[1]:
            i = lst[1, np.random.randint(cnt[1])]
        else:
            i = lst[0, np.random.randint(cnt[0])]
        s[i] = -s[i]; flips += 1
        setclass(i, klass(s, i, L, per), cls, pos, lst, cnt)
        for k in range(4):
            j = nbr(i, k, L, per)
            if j >= 0:
                setclass(j, klass(s, j, L, per), cls, pos, lst, cnt)
    fin = topology(s, L, per)
    while ci < nc:
        topo[ci] = fin; ci += 1
    topo[nc] = fin
    return topo, frozen, t, flips


def wilson(k, n, z=1.959963984540054):
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [c - h, c + h]


def batch(L, per, n, seed0):
    nc = len(CHECK)
    counts = np.zeros((nc + 1, len(CODES)), np.int64)
    changed = np.zeros(nc, np.int64)       # final topology differs from checkpoint
    frozen_by = {c: 0 for c in CODES}; tfreeze = []
    t0 = time.time(); fl = 0
    for r in range(n):
        topo, frozen, t, flips = run(L, per, seed0 + r, CHECK, T_END)
        fl += flips
        for c in range(nc + 1): counts[c, topo[c]] += 1
        for c in range(nc): changed[c] += topo[c] != topo[nc]
        if frozen:
            frozen_by[CODES[topo[nc]]] += 1; tfreeze.append(t / L**2)
    fin = counts[nc]
    res = {'L': L, 'bc': 'periodic' if per else 'free', 'runs': n, 'seed0': seed0,
           'final_counts': {CODES[k]: int(fin[k]) for k in range(len(CODES))},
           'checkpoint_counts': {f't={CHECK[c]}L^2': {CODES[k]: int(counts[c, k]) for k in range(len(CODES))} for c in range(nc)},
           'final_differs_from_checkpoint': {f't={CHECK[c]}L^2': int(changed[c]) for c in range(nc)},
           'frozen_runs_by_final_topology': frozen_by,
           'median_freeze_time_over_L2': float(np.median(tfreeze)) if tfreeze else None,
           'mean_flips_per_run': fl / n, 'seconds': round(time.time() - t0, 1)}
    # p_stripe: absorbed in a FROZEN straight-stripe state (no flippable spin left)
    k_st = int(frozen_by['stripe']); res['stripe_topology_not_yet_frozen'] = int(fin[2]) - k_st
    res['p_stripe'] = k_st / n; res['p_stripe_wilson95'] = wilson(k_st, n)
    if per:
        k_d = int(fin[3]); res['p_diag'] = k_d / n; res['p_diag_wilson95'] = wilson(k_d, n)
        k_o = int(fin[4]); res['p_other_winding'] = k_o / n; res['p_other_wilson95'] = wilson(k_o, n)
        k_g = int(fin[0] + fin[1]); res['p_ground_or_cross'] = k_g / n; res['p_ground_or_cross_wilson95'] = wilson(k_g, n)
    else:
        k_g = int(fin[0] + fin[1]); res['p_ground_or_cross'] = k_g / n; res['p_ground_or_cross_wilson95'] = wilson(k_g, n)
    return res


if __name__ == '__main__':
    plan = json.loads(sys.argv[1]); out = sys.argv[2]
    run(8, True, 1, CHECK, T_END); run(8, False, 1, CHECK, T_END)   # compile
    results = []
    for L, bc, n in plan:
        per = bc == 'periodic'
        seed0 = 1000003 * L + (0 if per else 500000)
        r = batch(L, per, n, seed0); results.append(r)
        print(json.dumps({k: r[k] for k in ('L', 'bc', 'runs', 'p_stripe', 'p_stripe_wilson95', 'final_counts', 'seconds')}), flush=True)
        json.dump(results, open(out, 'w'), indent=1)
