"""Exact diagonalization of the Hubbard model on small graphs (numpy/scipy only).

Hamiltonian (single-particle hopping matrix h, real symmetric, h_xx = 0):

    H = sum_{x,y,sigma} h_xy c+_{x sigma} c_{y sigma} + sum_x U_x n_{x up} n_{x dn}

Lieb's survey (cond-mat/9311033, eq. 1.1) writes the kinetic energy as
K = -sum t_xy c+ c, so t_xy = -h_xy.  The usual "H = -t sum c+c" with t = 1
is h = -1 on every bond.  U = +inf is handled exactly by restricting to the
no-double-occupancy subspace (H_inf = P K P).

Basis: |u, d> = prod_{x in u} c+_{x up} prod_{y in d} c+_{y dn} |0>, sites in
increasing order, all up operators to the left of all down operators.  With
this ordering a hop of one species picks up a sign from that species only, so
H = K_up (x) 1 + 1 (x) K_dn + diag(U).  The many-body vector is stored as a
matrix V[i_up, i_dn] and H is applied without building the full matrix.

Sectors: fixed N_up, N_dn (fixed N and S_z = (N_up - N_dn)/2).
Total spin: <S^2> = ||S+ psi||^2 + S_z^2 + S_z, using S^2 = S- S+ + S_z^2 + S_z.
"""
from __future__ import annotations

import os

# ARPACK + multithreaded BLAS on these small dense blocks is ~25x slower than one thread.
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import itertools
from functools import lru_cache

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla


def popcount(a: np.ndarray) -> np.ndarray:
    a = np.asarray(a, dtype=np.int64)
    c = np.zeros_like(a)
    while np.any(a):
        c += a & 1
        a = a >> 1
    return c


@lru_cache(maxsize=None)
def species_basis(L: int, n: int) -> tuple[np.ndarray, dict]:
    states = np.array(sorted(sum(1 << i for i in c) for c in itertools.combinations(range(L), n)), dtype=np.int64)
    index = {int(s): i for i, s in enumerate(states)}
    return states, index


def species_hopping(h: np.ndarray, n: int) -> sp.csr_matrix:
    """Matrix of sum_{xy} h_xy c+_x c_y for one spin species with n particles."""
    L = h.shape[0]
    states, index = species_basis(L, n)
    rows, cols, vals = [], [], []
    bonds = [(x, y, h[x, y]) for x in range(L) for y in range(L) if x != y and h[x, y] != 0.0]
    for j, s in enumerate(states):
        s = int(s)
        for x, y, hxy in bonds:
            if (s >> y) & 1 and not (s >> x) & 1:
                lo, hi = min(x, y), max(x, y)
                between = bin(s & (((1 << hi) - 1) ^ ((1 << (lo + 1)) - 1))).count("1")
                t = s ^ (1 << y) ^ (1 << x)
                rows.append(index[t])
                cols.append(j)
                vals.append(hxy * (-1.0) ** between)
    D = len(states)
    return sp.csr_matrix((vals, (rows, cols)), shape=(D, D))


class Sector:
    """Fixed (N_up, N_dn) sector of the Hubbard model on graph with hopping h."""

    def __init__(self, h, U, n_up: int, n_dn: int):
        h = np.asarray(h, dtype=float)
        assert np.allclose(h, h.T) and np.allclose(np.diag(h), 0)
        self.h, self.L, self.n_up, self.n_dn = h, h.shape[0], n_up, n_dn
        L = self.L
        Uv = np.full(L, float(U)) if np.isscalar(U) else np.asarray(U, dtype=float)
        self.U = Uv
        self.infinite = bool(np.all(np.isinf(Uv)))
        assert self.infinite or np.all(np.isfinite(Uv))
        self.su, _ = species_basis(L, n_up)
        self.sd, _ = species_basis(L, n_dn)
        self.Ku = species_hopping(h, n_up)
        self.KdT = species_hopping(h, n_dn).T.tocsr()
        self.shape2 = (len(self.su), len(self.sd))
        overlap = self.su[:, None] & self.sd[None, :]
        if self.infinite:
            self.mask = overlap == 0
            self.flat = np.flatnonzero(self.mask.ravel())
            self.dim = len(self.flat)
        else:
            diag = np.zeros(self.shape2)
            for x in range(L):
                diag += Uv[x] * (((overlap >> x) & 1) != 0)
            self.diag = diag
            self.dim = self.shape2[0] * self.shape2[1]

    # vector <-> matrix
    def to_mat(self, v):
        if self.infinite:
            M = np.zeros(self.shape2[0] * self.shape2[1], dtype=v.dtype)
            M[self.flat] = v
            return M.reshape(self.shape2)
        return v.reshape(self.shape2)

    def from_mat(self, M):
        return M.ravel()[self.flat] if self.infinite else M.ravel()

    def matvec(self, v):
        V = self.to_mat(np.asarray(v).ravel())
        W = self.Ku @ V + (self.KdT.T @ V.T).T
        if not self.infinite:
            W = W + self.diag * V
        return self.from_mat(W)

    def dense(self):
        return np.column_stack([self.matvec(e) for e in np.eye(self.dim)])

    def lowest(self, k: int = 2, tol: float = 1e-10):
        """Lowest k eigenpairs (ascending)."""
        k = min(k, self.dim)
        if self.dim <= 1500:
            w, V = np.linalg.eigh(self.dense())
            return w[:k], V[:, :k]
        op = spla.LinearOperator((self.dim, self.dim), matvec=self.matvec, dtype=float)
        rng = np.random.default_rng(12345)
        w, V = spla.eigsh(op, k=k, which="SA", tol=tol, v0=rng.standard_normal(self.dim),
                          ncv=(max(2 * k + 30, 40) if self.dim < 2_000_000 else 2 * k + 18), maxiter=20000)
        o = np.argsort(w)
        return w[o], V[:, o]

    def s_plus(self, v):
        """S+ psi as a matrix in the (n_up+1, n_dn-1) sector's species bases."""
        assert self.n_dn >= 1 and self.n_up < self.L
        V = self.to_mat(np.asarray(v).ravel())
        su2, iu2 = species_basis(self.L, self.n_up + 1)
        sd2, id2 = species_basis(self.L, self.n_dn - 1)
        out = np.zeros((len(su2), len(sd2)))
        for x in range(self.L):
            bit = 1 << x
            below = bit - 1
            selu = np.flatnonzero((self.su & bit) == 0)
            seld = np.flatnonzero((self.sd & bit) != 0)
            if len(selu) == 0 or len(seld) == 0:
                continue
            newu = np.array([iu2[int(s | bit)] for s in self.su[selu]])
            newd = np.array([id2[int(s ^ bit)] for s in self.sd[seld]])
            sgu = (-1.0) ** popcount(self.su[selu] & below)
            sgd = (-1.0) ** (popcount(self.sd[seld] & below) + self.n_up)
            out[np.ix_(newu, newd)] += (sgu[:, None] * sgd[None, :]) * V[np.ix_(selu, seld)]
        return out

    def s2(self, v):
        v = np.asarray(v).ravel()
        v = v / np.linalg.norm(v)
        sz = 0.5 * (self.n_up - self.n_dn)
        plus = 0.0 if (self.n_dn == 0 or self.n_up == self.L) else float(np.sum(self.s_plus(v) ** 2))
        return plus + sz * sz + sz


def spin_from_s2(s2: float) -> float:
    return 0.5 * (-1.0 + np.sqrt(1.0 + 4.0 * max(s2, 0.0)))


def ground_state_spin(h, U, N: int, k: int = 3, tol_deg: float = 1e-8, max_sz=None):
    """Ground state of N electrons: energy, spin from <S^2>, gap in the minimal-S_z sector,
    and the spin read off independently from the lowest energy in every S_z sector.
    max_sz limits the sectors scanned (S_z <= max_sz); if the ground energy is still
    reached at S_z = max_sz the sector scan is reported as inconclusive."""
    L = np.asarray(h).shape[0]
    n_up_min = (N + 1) // 2
    sectors = {}
    for n_up in range(n_up_min, min(N, L) + 1):
        n_dn = N - n_up
        if max_sz is not None and 0.5 * (n_up - n_dn) > max_sz + 1e-9:
            break
        if n_dn < 0 or n_dn > L:
            continue
        sec = Sector(h, U, n_up, n_dn)
        if sec.dim == 0:
            continue
        w, V = sec.lowest(k=k if n_up == n_up_min else 1)
        sectors[n_up] = (sec, w, V)
    sec0, w0, V0 = sectors[n_up_min]
    E0 = float(w0[0])
    e_by_sz = {0.5 * (2 * nu - N): float(sectors[nu][1][0]) for nu in sorted(sectors)}
    scale = max(1.0, abs(E0))
    S_levels = max(sz for sz, e in e_by_sz.items() if abs(e - E0) <= tol_deg * scale)
    scan_top = max(e_by_sz)
    conclusive = not (S_levels == scan_top and scan_top < 0.5 * min(N, 2 * L - N))
    s2 = sec0.s2(V0[:, 0])
    gap = float(w0[1] - w0[0]) if len(w0) > 1 else float("inf")
    return {
        "E0": E0,
        "S2": s2,
        "S_from_S2": float(spin_from_s2(s2)),
        "S_from_sector_energies": float(S_levels),
        "sector_scan_conclusive": bool(conclusive),
        "gap_in_min_Sz_sector": gap,
        "unique_up_to_2S+1": bool(gap > tol_deg * scale),
        "E0_by_Sz": e_by_sz,
        "dim_min_Sz_sector": int(sec0.dim),
    }


# ---------------------------------------------------------------- graphs
def adjacency(L, edges, w=None):
    h = np.zeros((L, L))
    for i, (a, b) in enumerate(edges):
        val = 1.0 if w is None else w[i]
        h[a, b] = h[b, a] = val
    return h


def bipartition(h):
    """2-colouring of a connected graph, or None if not bipartite."""
    L = h.shape[0]
    col = -np.ones(L, dtype=int)
    col[0] = 0
    stack = [0]
    while stack:
        x = stack.pop()
        for y in np.flatnonzero(h[x]):
            if col[y] < 0:
                col[y] = 1 - col[x]
                stack.append(y)
            elif col[y] == col[x]:
                return None
    if np.any(col < 0):
        raise ValueError("graph not connected")
    return col


def ring(L, twist=1.0):
    e = [(i, i + 1) for i in range(L - 1)]
    h = adjacency(L, e)
    h[0, L - 1] = h[L - 1, 0] = twist
    return h


def torus(Lx, Ly):
    idx = lambda x, y: (x % Lx) + Lx * (y % Ly)
    edges = set()
    for x in range(Lx):
        for y in range(Ly):
            for dx, dy in ((1, 0), (0, 1)):
                a, b = idx(x, y), idx(x + dx, y + dy)
                if a != b:
                    edges.add((min(a, b), max(a, b)))
    return adjacency(Lx * Ly, sorted(edges))


def triangular_torus(Lx, Ly):
    idx = lambda x, y: (x % Lx) + Lx * (y % Ly)
    edges = set()
    for x in range(Lx):
        for y in range(Ly):
            for dx, dy in ((1, 0), (0, 1), (1, -1)):
                a, b = idx(x, y), idx(x + dx, y + dy)
                if a != b:
                    edges.add((min(a, b), max(a, b)))
    return adjacency(Lx * Ly, sorted(edges))


def decorate(n_vertices, edges, dangling=()):
    """Put a new site on every edge (the survey's construction); 'dangling' adds a
    pendant site to each listed original vertex. Returns h (original vertices first)."""
    L = n_vertices
    new_edges = []
    for a, b in edges:
        m = L
        L += 1
        new_edges += [(a, m), (m, b)]
    for v in dangling:
        new_edges.append((v, L))
        L += 1
    return adjacency(L, new_edges)


def self_test(seed: int = 7) -> dict:
    """Internal consistency checks: S^2 spectrum is s(s+1), [H, S^2] = 0 on random data,
    U = 0 energy equals the filled single-particle levels."""
    rng = np.random.default_rng(seed)
    L = 5
    edges = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (0, 2)]
    h = adjacency(L, edges, rng.normal(size=len(edges)))
    Uv = rng.uniform(0.5, 3.0, size=L)
    sec = Sector(h, Uv, 3, 2)
    Hd = sec.dense()
    # S^2 as a dense matrix in this sector
    S2 = np.column_stack([
        (lambda e: (sec_minus_plus(sec, e)))(e) for e in np.eye(sec.dim)])
    ev = np.linalg.eigvalsh(S2)
    ss = np.array([spin_from_s2(x) for x in ev])
    ok_quant = bool(np.allclose(2 * ss, np.round(2 * ss), atol=1e-9))
    comm = float(np.abs(Hd @ S2 - S2 @ Hd).max())
    # U = 0 check
    sec0 = Sector(h, 0.0, 3, 2)
    e1 = np.linalg.eigvalsh(h)
    exact0 = e1[:3].sum() + e1[:2].sum()
    e_ed0 = float(np.linalg.eigvalsh(sec0.dense())[0])
    return {"S2_eigen_quantised": ok_quant, "max_abs_[H,S2]": comm,
            "U0_energy_error": abs(e_ed0 - exact0),
            "passed": bool(ok_quant and comm < 1e-10 and abs(e_ed0 - exact0) < 1e-10)}


def sec_minus_plus(sec: Sector, v):
    """Dense helper for tests: S^2 v within the sector (S- S+ + Sz^2 + Sz)."""
    sz = 0.5 * (sec.n_up - sec.n_dn)
    if sec.n_dn == 0 or sec.n_up == sec.L:
        return (sz * sz + sz) * v
    P = sec.s_plus(v)  # in (n_up+1, n_dn-1)
    # apply S- = (S+)^T: build S+ on the dense basis and transpose via linear algebra
    dimp = P.size
    cols = np.column_stack([sec.s_plus(e).ravel() for e in np.eye(sec.dim)])  # (dimp, dim)
    return cols.T @ P.ravel() + (sz * sz + sz) * v


def brute_force_ground_spin(h, U, N: int):
    """Independent check for tiny graphs (2L <= 12 modes): Jordan-Wigner matrices on the whole
    Fock space, H and S^2 built from c operators directly, ground state of the N-electron block.
    Returns (E0, degeneracy, list of S(S+1) values on the ground eigenspace)."""
    h = np.asarray(h, float)
    L = h.shape[0]
    M = 2 * L  # mode 2x = (x, up), 2x+1 = (x, dn)
    I2, Z = np.eye(2), np.diag([1.0, -1.0])
    a = np.array([[0.0, 1.0], [0.0, 0.0]])  # annihilates occupied (|1> -> |0>) in basis (|0>,|1>)
    ops = []
    for m in range(M):
        mats = [Z] * m + [a] + [I2] * (M - m - 1)
        op = mats[0]
        for k in mats[1:]:
            op = np.kron(op, k)
        ops.append(op)
    c = lambda x, s: ops[2 * x + s]
    cd = lambda x, s: ops[2 * x + s].T
    Uv = np.full(L, float(U)) if np.isscalar(U) else np.asarray(U, float)
    D = 2 ** M
    Hm = np.zeros((D, D))
    for x in range(L):
        for y in range(L):
            if h[x, y] != 0:
                for s in (0, 1):
                    Hm += h[x, y] * cd(x, s) @ c(y, s)
        Hm += Uv[x] * (cd(x, 0) @ c(x, 0)) @ (cd(x, 1) @ c(x, 1))
    Sp = sum(cd(x, 0) @ c(x, 1) for x in range(L))
    Sz = 0.5 * sum(cd(x, 0) @ c(x, 0) - cd(x, 1) @ c(x, 1) for x in range(L))
    S2 = Sp.T @ Sp + Sz @ Sz + Sz
    Nop = np.diag(sum(cd(x, s) @ c(x, s) for x in range(L) for s in (0, 1)))
    idx = np.flatnonzero(np.isclose(Nop, N))
    w, V = np.linalg.eigh(Hm[np.ix_(idx, idx)])
    g = V[:, np.abs(w - w[0]) < 1e-9]
    s2 = np.linalg.eigvalsh(g.T @ S2[np.ix_(idx, idx)] @ g)
    return float(w[0]), int(g.shape[1]), [float(round(v, 9)) for v in s2]
