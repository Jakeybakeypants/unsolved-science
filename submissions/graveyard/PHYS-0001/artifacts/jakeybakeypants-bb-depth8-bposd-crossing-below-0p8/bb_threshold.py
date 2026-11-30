#!/usr/bin/env python3
"""Circuit-level memory benchmark for bivariate bicycle (BB) qLDPC codes (PHYS-0001.M2).

What this script does, end to end, with no hidden inputs:

1. Builds the BB codes of Bravyi et al., "High-threshold and low-overhead fault-tolerant
   quantum memory", Nature 627, 778 (2024), arXiv:2308.07915 (Table 3 of the arXiv version):
   H_X = [A | B], H_Z = [B^T | A^T] with x = S_l (x) I_m, y = I_l (x) S_m.
2. Builds a Stim memory circuit that repeats the paper's depth-8 syndrome cycle
   (Supplementary "Syndrome measurement circuit", Table "Depth-8 syndrome measurement cycle
   circuit"): 7 CNOT layers, X-check qubits prepared in round 1 and measured in round 8,
   Z-check qubits measured in round 7 and re-prepared in round 8.
3. Adds the paper's "standard circuit-based depolarizing noise" of strength p to every
   operation: two-qubit depolarizing after each CNOT, single-qubit depolarizing on each idle
   data qubit (rounds 1, 7, 8), preparation of the orthogonal state, flipped measurement
   outcome. Two boundary conventions are available (see build_memory_circuit).
4. Samples with Stim (fixed seeds), decodes the detector error model with BP-OSD
   (ldpc.BpOsdDecoder) and counts a logical error when any of the k logical observables is
   predicted wrongly. Two experiments:
     mode "memory": a Z-basis (or X-basis) memory experiment, Stim detector sampler.
     mode "joint":  the paper's protocol. Pauli-frame simulation (stim.FlipSimulator) of
                    N_c noisy cycles followed by an ideal readout of both syndromes; X-type
                    and Z-type errors are decoded separately and a logical error is any
                    wrong logical X or Z observable.
5. Reports the logical error rate per syndrome cycle, p_L = 1 - (1 - P_L)^(1/N_c), with
   N_c = d cycles, Wilson intervals, the crossing points between code sizes and each code's
   pseudo-threshold, with bootstrap intervals.

Requirements (pinned): see requirements.txt (stim==1.16.0, ldpc==2.4.1, numpy, scipy).

Usage:
  python bb_threshold.py validate                 # code parameters, circuit checks, DEM sizes
  python bb_threshold.py run --plan smoke --out smoke.json      # a few seconds
  python bb_threshold.py all --outdir . --workers 4             # everything, about 0.8 CPU-hours
  python bb_threshold.py analyze results-main.json              # recompute the analysis from counts
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import multiprocessing as mp
import os
import platform
import sys
import time

import numpy as np
import scipy.sparse as sp
import stim

BASE_SEED = 20261130

# --------------------------------------------------------------------------------------
# Codes (arXiv:2308.07915, Table 3). Terms are (x exponent, y exponent), in the order the
# paper writes them: A = A1 + A2 + A3, B = B1 + B2 + B3. The order matters for the circuit.
# --------------------------------------------------------------------------------------
CODES = {
    "bb72": {"l": 6, "m": 6, "A": [(3, 0), (0, 1), (0, 2)], "B": [(0, 3), (1, 0), (2, 0)], "n": 72, "k": 12, "d": 6},
    "bb90": {"l": 15, "m": 3, "A": [(9, 0), (0, 1), (0, 2)], "B": [(0, 0), (2, 0), (7, 0)], "n": 90, "k": 8, "d": 10},
    "bb108": {"l": 9, "m": 6, "A": [(3, 0), (0, 1), (0, 2)], "B": [(0, 3), (1, 0), (2, 0)], "n": 108, "k": 8, "d": 10},
    "bb144": {"l": 12, "m": 6, "A": [(3, 0), (0, 1), (0, 2)], "B": [(0, 3), (1, 0), (2, 0)], "n": 144, "k": 12, "d": 12},
    "bb288": {"l": 12, "m": 12, "A": [(3, 0), (0, 2), (0, 7)], "B": [(0, 3), (1, 0), (2, 0)], "n": 288, "k": 12, "d": 18},
}


def monomial_perm(l: int, m: int, ex: int, ey: int) -> np.ndarray:
    """Permutation of x^ex y^ey as a map: perm[i] = j iff the matrix has a one at (row i, col j).

    Index i = a*m + b stands for x^a y^b; S_l has its one in row i at column i+1 (mod l).
    """
    idx = np.arange(l * m)
    a, b = idx // m, idx % m
    return ((a + ex) % l) * m + (b + ey) % m


def build_code(name: str) -> dict:
    c = CODES[name]
    l, m = c["l"], c["m"]
    n2 = l * m
    A = [monomial_perm(l, m, ex, ey) for ex, ey in c["A"]]
    B = [monomial_perm(l, m, ex, ey) for ex, ey in c["B"]]
    AT = [np.argsort(p) for p in A]  # transpose of a permutation matrix = inverse map
    BT = [np.argsort(p) for p in B]
    hx = np.zeros((n2, 2 * n2), dtype=np.uint8)
    hz = np.zeros((n2, 2 * n2), dtype=np.uint8)
    rows = np.arange(n2)
    for p in A:
        hx[rows, p] ^= 1
    for p in B:
        hx[rows, n2 + p] ^= 1
    for p in BT:
        hz[rows, p] ^= 1
    for p in AT:
        hz[rows, n2 + p] ^= 1
    assert not ((hx.astype(int) @ hz.T.astype(int)) % 2).any(), "H_X H_Z^T != 0"
    return {"name": name, "l": l, "m": m, "n": 2 * n2, "n2": n2, "A": A, "B": B, "AT": AT, "BT": BT,
            "hx": hx, "hz": hz, "k_paper": c["k"], "d_paper": c["d"]}


# ------------------------------- GF(2) linear algebra ---------------------------------
def gf2_rref(mat: np.ndarray) -> tuple[np.ndarray, list[int]]:
    a = (mat.copy() % 2).astype(np.uint8)
    pivots: list[int] = []
    r = 0
    for c in range(a.shape[1]):
        if r == a.shape[0]:
            break
        nz = np.nonzero(a[r:, c])[0]
        if nz.size == 0:
            continue
        piv = r + nz[0]
        if piv != r:
            a[[r, piv]] = a[[piv, r]]
        others = np.nonzero(a[:, c])[0]
        others = others[others != r]
        a[others] ^= a[r]
        pivots.append(c)
        r += 1
    return a[:r], pivots


def gf2_rank(mat: np.ndarray) -> int:
    return len(gf2_rref(mat)[1])


def gf2_nullspace(mat: np.ndarray) -> np.ndarray:
    red, pivots = gf2_rref(mat)
    ncols = mat.shape[1]
    free = [c for c in range(ncols) if c not in set(pivots)]
    basis = np.zeros((len(free), ncols), dtype=np.uint8)
    for i, f in enumerate(free):
        basis[i, f] = 1
        for r, pc in enumerate(pivots):
            if red[r, f]:
                basis[i, pc] = 1
    return basis


def logical_operators(h_commute: np.ndarray, h_stab: np.ndarray) -> np.ndarray:
    """k independent vectors of ker(h_commute) that are independent modulo rowspace(h_stab)."""
    ker = gf2_nullspace(h_commute)
    rank = gf2_rank(h_stab)
    cur = h_stab.copy()
    out = []
    for v in ker:
        cand = np.vstack([cur, v[None, :]])
        r = gf2_rank(cand)
        if r > rank:
            out.append(v)
            cur, rank = cand, r
    return np.array(out, dtype=np.uint8)


def code_parameters(code: dict) -> dict:
    n = code["n"]
    k = n - gf2_rank(code["hx"]) - gf2_rank(code["hz"])
    return {"n": n, "k": k, "max_check_weight": int(max(code["hx"].sum(1).max(), code["hz"].sum(1).max())),
            "max_qubit_degree": int(max(code["hx"].sum(0).max(), code["hz"].sum(0).max()))}


# ------------------------------------ circuit -----------------------------------------
def build_memory_circuit(code: dict, p: float, cycles: int, basis: str = "Z", boundary: str = "noisy") -> stim.Circuit:
    """Memory experiment with the depth-8 syndrome cycle of arXiv:2308.07915.

    Qubit registers (n2 = n/2 each): q(X) = 0.., q(L) = n2.., q(R) = 2*n2.., q(Z) = 3*n2..
    Rounds of one syndrome cycle (i runs over 0..n2-1):
      1: InitX q(X,i);            CNOT q(R,A1^T(i)) -> q(Z,i);   idle q(L)
      2: CNOT q(X,i) -> q(L,A2(i)); CNOT q(R,A3^T(i)) -> q(Z,i)
      3: CNOT q(X,i) -> q(R,B2(i)); CNOT q(L,B1^T(i)) -> q(Z,i)
      4: CNOT q(X,i) -> q(R,B1(i)); CNOT q(L,B2^T(i)) -> q(Z,i)
      5: CNOT q(X,i) -> q(R,B3(i)); CNOT q(L,B3^T(i)) -> q(Z,i)
      6: CNOT q(X,i) -> q(L,A1(i)); CNOT q(R,A2^T(i)) -> q(Z,i)
      7: CNOT q(X,i) -> q(L,A3(i)); MeasZ q(Z,i);                idle q(R)
      8: MeasX q(X,i);            InitZ q(Z,i);                  idle q(L), idle q(R)

    Noise of strength p (the paper's "standard circuit-based depolarizing noise model"):
      CNOT -> DEPOLARIZE2(p) after it; idle -> DEPOLARIZE1(p); InitZ -> X_ERROR(p) after the
      reset; InitX -> Z_ERROR(p) after the reset; MeasZ / MeasX -> outcome flipped with
      probability p (Stim's M(p) / MX(p)).

    boundary = "noisy": data qubits are reset with a preparation error (p), the first Z-check
      preparation is noisy, and the final transversal data measurement has flip probability p.
      Every prep and measurement in the experiment is faulty. This is the main setting.
    boundary = "ideal": noiseless data preparation, noiseless first Z-check preparation and a
      noiseless final data measurement, as in the paper's simulation ("adding one noiseless
      cycle at the end"). Used for validation against the paper and as a sensitivity check.

    Detectors: only the checks of the memory basis (Z checks for basis "Z"), as in the paper's
    separate decoding of X- and Z-type errors. Observables: the k logical operators of the
    memory basis.
    """
    assert basis in ("Z", "X") and boundary in ("noisy", "ideal")
    n2 = code["n2"]
    A1, A2, A3 = code["A"]
    B1, B2, B3 = code["B"]
    A1T, A2T, A3T = code["AT"]
    B1T, B2T, B3T = code["BT"]
    qX = np.arange(n2)
    qL = n2 + np.arange(n2)
    qR = 2 * n2 + np.arange(n2)
    qZ = 3 * n2 + np.arange(n2)
    data = np.concatenate([qL, qR])
    pb = p if boundary == "noisy" else 0.0

    def pairs(ctrl, targ) -> list[int]:
        out = np.empty(2 * len(ctrl), dtype=np.int64)
        out[0::2], out[1::2] = ctrl, targ
        return out.tolist()

    def cnot_layer(circ: stim.Circuit, *layers) -> None:
        targets: list[int] = []
        for ctrl, targ in layers:
            targets += pairs(ctrl, targ)
        assert len(set(targets)) == len(targets), "a qubit is used twice in one round"
        circ.append("CX", targets)
        if p > 0:
            circ.append("DEPOLARIZE2", targets, p)

    def idle(circ: stim.Circuit, qubits) -> None:
        if p > 0:
            circ.append("DEPOLARIZE1", list(qubits), p)

    def cycle(first: bool) -> stim.Circuit:
        c = stim.Circuit()
        # Round 1
        c.append("RX", qX.tolist())
        if p > 0:
            c.append("Z_ERROR", qX.tolist(), p)
        cnot_layer(c, (qR[A1T], qZ))
        idle(c, qL)
        c.append("TICK")
        # Rounds 2-6
        cnot_layer(c, (qX, qL[A2]), (qR[A3T], qZ)); c.append("TICK")
        cnot_layer(c, (qX, qR[B2]), (qL[B1T], qZ)); c.append("TICK")
        cnot_layer(c, (qX, qR[B1]), (qL[B2T], qZ)); c.append("TICK")
        cnot_layer(c, (qX, qR[B3]), (qL[B3T], qZ)); c.append("TICK")
        cnot_layer(c, (qX, qL[A1]), (qR[A2T], qZ)); c.append("TICK")
        # Round 7
        cnot_layer(c, (qX, qL[A3]))
        c.append("M", qZ.tolist(), p) if p > 0 else c.append("M", qZ.tolist())
        idle(c, qR)
        if basis == "Z":
            for i in range(n2):
                recs = [stim.target_rec(-n2 + i)]
                if not first:
                    recs.append(stim.target_rec(-3 * n2 + i))  # same check, previous cycle
                c.append("DETECTOR", recs)
        c.append("TICK")
        # Round 8
        c.append("MX", qX.tolist(), p) if p > 0 else c.append("MX", qX.tolist())
        c.append("R", qZ.tolist())
        if p > 0:
            c.append("X_ERROR", qZ.tolist(), p)
        idle(c, data)
        if basis == "X":
            for i in range(n2):
                recs = [stim.target_rec(-n2 + i)]
                if not first:
                    recs.append(stim.target_rec(-3 * n2 + i))
                c.append("DETECTOR", recs)
        c.append("TICK")
        return c

    circ = stim.Circuit()
    # Round 0: logical preparation and the first Z-check preparation.
    circ.append("R" if basis == "Z" else "RX", data.tolist())
    circ.append("R", qZ.tolist())
    if pb > 0:
        circ.append("X_ERROR" if basis == "Z" else "Z_ERROR", data.tolist(), pb)
        circ.append("X_ERROR", qZ.tolist(), pb)
    circ.append("TICK")
    circ += cycle(first=True)
    if cycles > 1:
        circ += cycle(first=False) * (cycles - 1)
    # Final transversal data measurement.
    meas = "M" if basis == "Z" else "MX"
    circ.append(meas, data.tolist(), pb) if pb > 0 else circ.append(meas, data.tolist())
    n = 2 * n2
    checks = code["hz"] if basis == "Z" else code["hx"]
    # Offset from the final data measurements back to this basis' last check measurement:
    # Z checks are measured before the X checks of the same cycle.
    back = n + n2 + n2 if basis == "Z" else n + n2
    for i in range(n2):
        recs = [stim.target_rec(-n + int(q)) for q in np.nonzero(checks[i])[0]]
        recs.append(stim.target_rec(-back + i))
        circ.append("DETECTOR", recs)
    logicals = logical_operators(code["hx"], code["hz"]) if basis == "Z" else logical_operators(code["hz"], code["hx"])
    for j, row in enumerate(logicals):
        circ.append("OBSERVABLE_INCLUDE", [stim.target_rec(-n + int(q)) for q in np.nonzero(row)[0]], j)
    return circ


def dem_to_matrices(dem: stim.DetectorErrorModel) -> tuple[sp.csc_matrix, sp.csc_matrix, np.ndarray]:
    """Check matrix (detectors x faults), observable matrix (observables x faults), priors.

    Faults with the same detectors and observables are merged into one column with
    probability p1 (1 - p2) + p2 (1 - p1), as in the paper's decoding matrices. Stim already
    merges most of them, but its loop folding of the repeated cycle leaves duplicates.
    """
    merged: dict[tuple, float] = {}
    for inst in dem.flattened():
        if inst.type != "error":
            continue
        dets, obs = set(), set()
        for t in inst.targets_copy():
            if t.is_relative_detector_id():
                dets ^= {t.val}
            elif t.is_logical_observable_id():
                obs ^= {t.val}
        if not dets and not obs:
            continue
        key = (tuple(sorted(dets)), tuple(sorted(obs)))
        q = inst.args_copy()[0]
        prev = merged.get(key, 0.0)
        merged[key] = prev * (1 - q) + q * (1 - prev)
    rows, cols, lrows, lcols, priors = [], [], [], [], []
    for j, ((dets, obs), q) in enumerate(merged.items()):
        rows += dets; cols += [j] * len(dets)
        lrows += obs; lcols += [j] * len(obs)
        priors.append(q)
    ncol = len(merged)
    h = sp.csc_matrix((np.ones(len(rows), dtype=np.uint8), (rows, cols)), shape=(dem.num_detectors, ncol))
    lmat = sp.csc_matrix((np.ones(len(lrows), dtype=np.uint8), (lrows, lcols)), shape=(dem.num_observables, ncol))
    return h, lmat, np.array(priors)


# ------------------------------------ decoding ----------------------------------------
DECODERS = {
    # Min-sum BP followed by combination-sweep OSD of order 7: the decoder family and OSD
    # setting of the paper's released code. That code allows 10,000 BP iterations; here
    # the cap is 100 (plan "decoder" measures what a cap of 1,000 changes).
    "bposd_cs7": {"kind": "bposd", "max_iter": 100, "ms_scaling_factor": 1.0, "osd_method": "OSD_CS", "osd_order": 7},
    "bposd_cs7_iter1000": {"kind": "bposd", "max_iter": 1000, "ms_scaling_factor": 1.0, "osd_method": "OSD_CS", "osd_order": 7},
    "bposd_cs20": {"kind": "bposd", "max_iter": 100, "ms_scaling_factor": 1.0, "osd_method": "OSD_CS", "osd_order": 20},
    "bposd_osd0": {"kind": "bposd", "max_iter": 100, "ms_scaling_factor": 1.0, "osd_method": "OSD_0", "osd_order": 0},
    # Normalized min-sum (scaling 0.625), the BP variant of the merged M2 submission.
    "bposd_cs7_ms0625": {"kind": "bposd", "max_iter": 100, "ms_scaling_factor": 0.625, "osd_method": "OSD_CS", "osd_order": 7},
}


def make_decoder(h: sp.csc_matrix, priors: np.ndarray, spec: dict):
    import ldpc
    if spec["kind"] == "bposd":
        return ldpc.BpOsdDecoder(h, error_channel=priors.tolist(), bp_method="minimum_sum",
                                 max_iter=spec["max_iter"], ms_scaling_factor=spec["ms_scaling_factor"],
                                 schedule="parallel", osd_method=spec["osd_method"], osd_order=spec["osd_order"])
    if spec["kind"] == "bplsd":
        from ldpc.bplsd_decoder import BpLsdDecoder
        return BpLsdDecoder(h, error_channel=priors.tolist(), bp_method="minimum_sum",
                            max_iter=spec["max_iter"], ms_scaling_factor=spec["ms_scaling_factor"],
                            schedule="parallel", lsd_method=spec["lsd_method"], lsd_order=spec["lsd_order"])
    raise ValueError(spec["kind"])


_CACHE: dict = {}


def chunk_seed(*parts) -> int:
    digest = hashlib.sha256(repr(parts).encode()).digest()
    return int.from_bytes(digest[:8], "big") >> 1


def _sector(code: dict, p: float, cycles: int, basis: str, boundary: str, spec: dict) -> dict:
    circ = build_memory_circuit(code, p, cycles, basis, boundary)
    h, lmat, priors = dem_to_matrices(circ.detector_error_model())
    return {"circ": circ, "h": h, "lmat": lmat, "dec": make_decoder(h, priors, spec)}


def _count_failures(sector: dict, dets: np.ndarray, obs: np.ndarray) -> np.ndarray:
    dec, lmat = sector["dec"], sector["lmat"]
    fail = np.zeros(len(dets), dtype=bool)
    for s in range(len(dets)):
        e = dec.decode(np.ascontiguousarray(dets[s], dtype=np.uint8))
        fail[s] = np.any(((lmat @ e) % 2) != obs[s])
    return fail


def cycles_only_circuit(code: dict, p: float, cycles: int) -> stim.Circuit:
    """The N_c noisy syndrome cycles alone (no logical preparation or readout)."""
    full = build_memory_circuit(code, p, cycles, "Z", "ideal")
    out = stim.Circuit()
    for inst in full.flattened():
        if inst.name in ("DETECTOR", "OBSERVABLE_INCLUDE"):
            continue
        out.append(inst)
    n = code["n"]
    last = out[len(out) - 1]
    assert last.name == "M" and len(last.targets_copy()) == n  # the final data readout
    return out[:len(out) - 1]


def joint_frames(code: dict, p: float, cycles: int, shots: int, seed: int) -> dict:
    """Pauli-frame simulation of the paper's protocol; returns detector / observable flips.

    The frame starts as the identity (ideal encoded state), goes through N_c noisy cycles,
    and is then read out ideally: the final Z-check syndrome H_Z x and the logical values
    L_Z x for the X part x of the frame on the data qubits, and H_X z, L_X z for its Z part.
    Detector layout matches build_memory_circuit(..., boundary="ideal") in each basis.
    """
    n2, n = code["n2"], code["n"]
    sim = stim.FlipSimulator(batch_size=shots, disable_stabilizer_randomization=True, num_qubits=4 * n2, seed=seed)
    sim.do(cycles_only_circuit(code, p, cycles))
    xs, zs, mf, _, _ = sim.to_numpy(transpose=True, output_xs=True, output_zs=True, output_measure_flips=True)
    xs, zs = xs[:, n2:3 * n2].astype(np.uint8), zs[:, n2:3 * n2].astype(np.uint8)
    mf = mf.reshape(shots, cycles, 2, n2).astype(np.uint8)  # per cycle: Z checks, then X checks
    out = {}
    for basis, m, frame, checks, logicals in (
            ("Z", mf[:, :, 0, :], xs, code["hz"], logical_operators(code["hx"], code["hz"])),
            ("X", mf[:, :, 1, :], zs, code["hx"], logical_operators(code["hz"], code["hx"]))):
        det = np.empty((shots, cycles + 1, n2), dtype=np.uint8)
        det[:, 0] = m[:, 0]
        det[:, 1:cycles] = m[:, 1:] ^ m[:, :-1]
        det[:, cycles] = ((frame @ checks.T) % 2).astype(np.uint8) ^ m[:, -1]
        out[basis] = (det.reshape(shots, -1), ((frame @ logicals.T) % 2).astype(np.uint8))
    return out


def run_chunk(task: dict) -> dict:
    """Sample and decode one chunk of shots. Deterministic given the task (fixed seed)."""
    t0, c0 = time.time(), time.process_time()
    mode = task.get("mode", "memory")
    key = json.dumps({k: task[k] for k in ("code", "p", "cycles", "basis", "boundary", "decoder")} | {"mode": mode}, sort_keys=True)
    if _CACHE.get("key") != key:
        code = build_code(task["code"])
        _CACHE.clear()
        _CACHE.update(key=key, code=code)
        bases = ("Z", "X") if mode == "joint" else (task["basis"],)
        for b in bases:
            _CACHE[b] = _sector(code, task["p"], task["cycles"], b, task["boundary"], task["decoder"])
    # The seed does not depend on the decoder: decoder variants see the same samples.
    seed = chunk_seed(BASE_SEED, mode, task["code"], task["p"], task["cycles"], task["basis"], task["boundary"], task["chunk"])
    res = {k: task[k] for k in ("code", "p", "cycles", "basis", "boundary", "chunk", "shots")}
    if mode == "joint":
        fr = joint_frames(_CACHE["code"], task["p"], task["cycles"], task["shots"], seed)
        fz = _count_failures(_CACHE["Z"], *fr["Z"])
        fx = _count_failures(_CACHE["X"], *fr["X"])
        res.update(failures=int((fz | fx).sum()), failures_Z=int(fz.sum()), failures_X=int(fx.sum()))
    else:
        dets, obs = _CACHE[task["basis"]]["circ"].compile_detector_sampler(seed=seed).sample(task["shots"], separate_observables=True)
        res.update(failures=int(_count_failures(_CACHE[task["basis"]], dets, obs).sum()))
    res.update(mode=mode, seed=seed, wall=time.time() - t0, cpu=time.process_time() - c0)
    return res


# ------------------------------------ statistics --------------------------------------
def wilson(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n == 0:
        return (0.0, 1.0)
    ph = k / n
    den = 1 + z * z / n
    mid = (ph + z * z / (2 * n)) / den
    half = z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / den
    return (max(0.0, mid - half), min(1.0, mid + half))


def per_cycle(pshot: float, cycles: int) -> float:
    """p_L = 1 - (1 - P_L)^(1/N_c), the paper's logical error rate per syndrome cycle."""
    return 1.0 - (1.0 - min(pshot, 1 - 1e-12)) ** (1.0 / cycles)


def interp_roots(ps: np.ndarray, f: np.ndarray) -> list[float]:
    """Zeros of a function known at increasing ps, by linear interpolation in log p."""
    roots = []
    for i in range(len(ps) - 1):
        if not (np.isfinite(f[i]) and np.isfinite(f[i + 1])):
            continue
        if f[i] == 0:
            roots.append(float(ps[i]))
        elif f[i] * f[i + 1] < 0:
            t = f[i] / (f[i] - f[i + 1])
            roots.append(float(math.exp(math.log(ps[i]) + t * (math.log(ps[i + 1]) - math.log(ps[i])))))
    return roots


def first_upward_root(ps: np.ndarray, f: np.ndarray) -> tuple[float | None, int]:
    """(lowest p at which f goes from negative to positive, number of sign changes).

    Returns (inf, n) if f is negative on the whole grid and (-inf, n) if it starts positive.
    """
    ok = np.isfinite(f)
    ps, f = ps[ok], f[ok]
    n_changes = int(np.sum(f[:-1] * f[1:] < 0))
    if len(f) == 0:
        return None, 0
    if f[0] >= 0:
        return -math.inf, n_changes
    for i in range(len(ps) - 1):
        if f[i] < 0 <= f[i + 1]:
            t = f[i] / (f[i] - f[i + 1])
            return float(math.exp(math.log(ps[i]) + t * (math.log(ps[i + 1]) - math.log(ps[i])))), n_changes
    return math.inf, n_changes


def analyze(points: list[dict], n_boot: int = 2000, seed: int = BASE_SEED) -> dict:
    """Crossings between codes and pseudo-thresholds, with parametric-bootstrap intervals.

    points: dicts with code, p, cycles, k, shots, failures (one experiment series).
    crossing:a:b (b the larger code): the lowest p at which ln p_L(b) - ln p_L(a) goes from
      negative to positive, by piecewise-linear interpolation in ln p on the common grid.
      Below it the larger code has the lower logical error rate per cycle. This is the
      quantity a threshold claim needs: p_th cannot exceed it.
    crossing_per_logical_qubit:a:b: the same with p_L replaced by 1 - (1 - p_L)^(1/k).
    pseudo_threshold_kp:a: lowest p where p_L(p) rises above k p (the paper's break-even).
    log_ratio:a:b@p: ln(p_L(b) / p_L(a)) at a simulated p (no interpolation); positive
      means the larger code is worse there.
    Bootstrap: failures redrawn as Binomial(shots, failures/shots), independently per point.
      A draw in which the quantity stays negative on the whole grid counts as "above the
      grid" (+infinity) and one that starts positive as "below the grid" (-infinity), so
      the 2.5 and 97.5 percentiles are honest about the grid ends; a bound outside the
      grid is reported as null with the fractions of such draws next to it.
    """
    rng = np.random.default_rng(seed)
    codes = sorted({pt["code"] for pt in points}, key=lambda c: CODES[c]["n"])
    by = {c: sorted([pt for pt in points if pt["code"] == c], key=lambda pt: pt["p"]) for c in codes}

    def curves(draw: bool) -> dict:
        out = {}
        for c in codes:
            ps = np.array([pt["p"] for pt in by[c]])
            sh = np.array([pt["shots"] for pt in by[c]])
            fl = np.array([pt["failures"] for pt in by[c]])
            if draw:
                fl = rng.binomial(sh, fl / sh)
            pl = np.array([per_cycle(f / s, by[c][0]["cycles"]) for f, s in zip(fl, sh)])
            out[c] = (ps, pl)
        return out

    def ln(x: np.ndarray) -> np.ndarray:
        return np.where(x > 0, np.log(np.where(x > 0, x, 1.0)), np.nan)

    def estimates(cv: dict) -> dict:
        est = {}
        for i, a in enumerate(codes):
            ps, pla = cv[a]
            ka = by[a][0]["k"]
            if len(ps) >= 2:
                est[f"pseudo_threshold_kp:{a}"] = first_upward_root(ps, ln(pla) - np.log(ka * ps))
            for b in codes[i + 1:]:
                psb, plb = cv[b]
                kb = by[b][0]["k"]
                common = sorted(set(ps.tolist()) & set(psb.tolist()))
                if len(common) < 2:
                    continue
                ia = [ps.tolist().index(x) for x in common]
                ib = [psb.tolist().index(x) for x in common]
                diff = ln(plb[ib]) - ln(pla[ia])
                est[f"crossing:{a}:{b}"] = first_upward_root(np.array(common), diff)
                diff_q = ln(1 - (1 - plb[ib]) ** (1 / kb)) - ln(1 - (1 - pla[ia]) ** (1 / ka))
                est[f"crossing_per_logical_qubit:{a}:{b}"] = first_upward_root(np.array(common), diff_q)
                for x, dv in zip(common, diff):
                    est[f"log_ratio:{a}:{b}@{x:g}"] = float(dv) if np.isfinite(dv) else None
        return est

    def finite(x):
        return None if x is None or not math.isfinite(x) else float(x)

    point = estimates(curves(False))
    draws: dict[str, list] = {key: [] for key in point}
    for _ in range(n_boot):
        for key, v in estimates(curves(True)).items():
            draws[key].append(v)
    out = {}
    for key, v in point.items():
        if key.startswith("log_ratio"):
            arr = np.array([x for x in draws[key] if x is not None])
            out[key] = {"estimate": v, "ci95": [float(np.percentile(arr, 2.5)), float(np.percentile(arr, 97.5))],
                        "bootstrap_fraction_positive": float(np.mean(arr > 0))}
            continue
        vals = np.array([x[0] for x in draws[key] if x[0] is not None], dtype=float)
        lo, hi = (np.percentile(vals, q, method="lower") for q in (2.5, 97.5))
        out[key] = {
            "estimate": finite(v[0]),
            "estimate_note": None if finite(v[0]) is not None else ("larger code better (or p_L below k p) on the whole grid" if v[0] == math.inf else "no negative point at the start of the grid"),
            "sign_changes_in_point_estimate": v[1],
            "ci95": [finite(lo), finite(hi)],
            "bootstrap_draws": n_boot,
            "fraction_draws_above_grid": float(np.mean(vals == math.inf)),
            "fraction_draws_below_grid": float(np.mean(vals == -math.inf)),
            "fraction_draws_with_several_sign_changes": float(np.mean([x[1] > 1 for x in draws[key]])),
        }
    return out


# ------------------------------------ run plans ---------------------------------------
P_MAIN = [0.003, 0.004, 0.005, 0.0055, 0.006, 0.0065, 0.007, 0.0075, 0.008]
P_NEAR = [0.006, 0.0065, 0.007, 0.0075, 0.008]   # around the crossing, up to the 0.8% target

PLANS: dict = {
    # Z-basis memory, noise on every operation including data preparation and readout.
    # Shots shrink with code size because one BP-OSD decode costs 2 to 20 ms of CPU for
    # bb72 and 0.3 to 0.6 s for bb144.
    "main": {"series": [
        {"code": "bb72", "ps": P_MAIN, "shots": 10000, "chunk": 500},
        {"code": "bb144", "ps": P_NEAR, "shots": 200, "chunk": 25},
        {"code": "bb108", "ps": P_NEAR, "shots": 200, "chunk": 50},
        {"code": "bb90", "ps": P_NEAR, "shots": 200, "chunk": 50},
    ]},
    # The paper's protocol: both error types, ideal preparation and readout.
    "joint": {"series": [
        {"code": "bb72", "ps": [0.004, 0.005, 0.006, 0.007, 0.008], "shots": 1280, "chunk": 256, "mode": "joint", "boundary": "ideal"},
        {"code": "bb144", "ps": [0.006, 0.007], "shots": 96, "chunk": 16, "mode": "joint", "boundary": "ideal"},
    ]},
    # Decoder sensitivity on the first samples of plan "main" (same seeds).
    # (a) [[72,12,6]] at p = 0.7%: BP iteration cap 100 -> 1000, OSD-CS order 7 -> 20, OSD-0.
    # (b) BP cap 1000, and normalized min-sum (scaling 0.625), for the smallest and the largest
    #     code across the crossing, which gives crossing estimates with those decoders. The
    #     baseline results for the same 200 [[144,12,12]] samples are the points of plan "main".
    "decoder": {"series": [
        {"code": "bb72", "ps": [0.007], "shots": 2000, "chunk": 500, "decoder": d}
        for d in ("bposd_cs7", "bposd_cs7_iter1000", "bposd_cs20", "bposd_osd0")
    ] + [
        {"code": "bb144", "ps": [0.0065, 0.007, 0.0075], "shots": 200, "chunk": 25, "decoder": "bposd_cs7_iter1000"},
        {"code": "bb72", "ps": [0.0065, 0.0075], "shots": 2000, "chunk": 500, "decoder": "bposd_cs7_iter1000"},
        {"code": "bb72", "ps": [0.0065, 0.0075], "shots": 2000, "chunk": 500, "decoder": "bposd_cs7"},
        {"code": "bb144", "ps": [0.0065, 0.007, 0.0075], "shots": 200, "chunk": 25, "decoder": "bposd_cs7_ms0625"},
        {"code": "bb72", "ps": [0.0065, 0.007, 0.0075], "shots": 2000, "chunk": 500, "decoder": "bposd_cs7_ms0625"},
    ]},
    # Must reproduce two points of plan "main" exactly (same seeds, same shots).
    "repro_check": {"series": [{"code": "bb72", "ps": [0.004], "shots": 10000, "chunk": 500},
                               {"code": "bb144", "ps": [0.006], "shots": 200, "chunk": 25}]},
    # A few seconds: checks that the pipeline runs.
    "smoke": {"series": [
        {"code": "bb72", "ps": [0.005, 0.008], "shots": 400, "chunk": 100},
        {"code": "bb72", "ps": [0.005], "shots": 256, "chunk": 128, "mode": "joint", "boundary": "ideal"},
    ]},
}


def expand_plan(plan: dict) -> list[dict]:
    tasks = []
    for series in plan["series"]:
        cyc = series.get("cycles", CODES[series["code"]]["d"])
        mode = series.get("mode", "memory")
        for p in series["ps"]:
            shots, chunk = series["shots"], series["chunk"]
            for ch in range(math.ceil(shots / chunk)):
                name = series.get("decoder", "bposd_cs7")
                tasks.append({"code": series["code"], "p": p, "cycles": cyc, "mode": mode,
                              "basis": "XZ" if mode == "joint" else series.get("basis", "Z"),
                              "boundary": series.get("boundary", "noisy"), "decoder": DECODERS[name],
                              "decoder_name": name, "chunk": ch, "shots": min(chunk, shots - ch * chunk)})
    return tasks


def series_name(pt: dict) -> str:
    what = {"Z": "Z-basis memory (logical Z observables, Z-check detectors)",
            "X": "X-basis memory (logical X observables, X-check detectors)",
            "XZ": "both error types, logical error if any logical X or Z observable is wrong"}[pt["basis"]]
    how = "Stim detector sampler" if pt["mode"] == "memory" else "Pauli-frame simulation, paper's protocol"
    return f"{what}; boundary={pt['boundary']}; {how}; decoder={pt['decoder']}"


def run_plan(plan_name: str, out_path: str, workers: int, resume: str = "") -> None:
    """Run a plan. With resume=<earlier results file>, points of the plan that the file
    already holds complete (same code, experiment, p, decoder and number of shots) are taken
    from it instead of being recomputed; chunk seeds do not depend on the plan, so the counts
    are the ones a fresh run produces."""
    tasks = expand_plan(PLANS[plan_name])
    t_start = time.time()
    agg: dict = {}
    reused: list[str] = []
    if resume:
        planned: dict = {}
        for t in tasks:
            key = (t["code"], t["mode"], t["basis"], t["boundary"], t["p"], t["decoder_name"])
            planned[key] = planned.get(key, 0) + t["shots"]
        with open(resume, encoding="utf-8") as fh:
            old_points = json.load(fh)["points"]
        for pt in old_points:
            key = (pt["code"], pt["mode"], pt["basis"], pt["boundary"], pt["p"], pt["decoder"])
            if pt["mode"] == "memory" and planned.get(key) == pt["shots"] and pt["cycles"] == CODES[pt["code"]]["d"]:
                agg[key] = {k: pt[k] for k in ("code", "mode", "basis", "boundary", "decoder", "p", "cycles", "k", "shots", "failures", "cpu_seconds")}
                reused.append(f"{pt['code']} p={pt['p']:g} shots={pt['shots']}")
        tasks = [t for t in tasks if (t["code"], t["mode"], t["basis"], t["boundary"], t["p"], t["decoder_name"]) not in agg]
        print(f"resume: {len(reused)} complete points taken from {resume}; {len(tasks)} chunks left", flush=True)

    def add(res: dict, task: dict, basis: str, failures: int, timed: bool = True) -> None:
        key = (res["code"], res["mode"], basis, res["boundary"], res["p"], task["decoder_name"])
        a = agg.setdefault(key, {"code": res["code"], "mode": res["mode"], "basis": basis, "boundary": res["boundary"],
                                 "decoder": task["decoder_name"], "p": res["p"], "cycles": res["cycles"],
                                 "k": CODES[res["code"]]["k"], "shots": 0, "failures": 0, "cpu_seconds": 0.0})
        a["shots"] += res["shots"]; a["failures"] += failures
        a["cpu_seconds"] += res["cpu"] if timed else 0.0  # process CPU time of the worker

    with mp.Pool(workers) as pool:
        for i, res in enumerate(pool.imap(run_chunk, tasks, chunksize=1)):
            add(res, tasks[i], res["basis"], res["failures"])
            if res["mode"] == "joint":  # the two sectors of the same shots, reported separately
                add(res, tasks[i], "Z", res["failures_Z"], timed=False)
                add(res, tasks[i], "X", res["failures_X"], timed=False)
            if (i + 1) % 20 == 0 or i + 1 == len(tasks):
                print(f"[{time.time() - t_start:7.0f}s] {i + 1}/{len(tasks)} chunks; last {res['code']} p={res['p']} "
                      f"{res['failures']}/{res['shots']}", flush=True)
                write_results(plan_name, list(agg.values()), out_path + ".partial", time.time() - t_start, workers, boot=0)
    write_results(plan_name, list(agg.values()), out_path, time.time() - t_start, workers, reused=reused)
    if os.path.exists(out_path + ".partial"):
        os.remove(out_path + ".partial")
    print(f"wrote {out_path}")


def finish_point(pt: dict) -> dict:
    lo, hi = wilson(pt["failures"], pt["shots"])
    cyc = pt["cycles"]
    pt = dict(pt)
    pt["cpu_seconds"] = round(pt.get("cpu_seconds", 0.0), 1)
    pt["p_shot"] = pt["failures"] / pt["shots"]
    pt["p_shot_wilson95"] = [lo, hi]
    pt["p_cycle"] = per_cycle(pt["p_shot"], cyc)
    pt["p_cycle_wilson95"] = [per_cycle(lo, cyc), per_cycle(hi, cyc)]
    return pt


def grouped(points: list[dict]) -> dict:
    groups: dict = {}
    for pt in points:
        groups.setdefault(series_name(pt), []).append(pt)
    return groups


def write_results(plan_name: str, points: list[dict], out_path: str, wall: float, workers: int, boot: int = 2000,
                  reused: list[str] | None = None) -> None:
    import ldpc
    import scipy
    points = [finish_point(pt) for pt in sorted(points, key=lambda q: (q["mode"], q["basis"], q["boundary"], q["decoder"], CODES[q["code"]]["n"], q["p"]))]
    analysis = {g: analyze(pts, n_boot=boot) for g, pts in grouped(points).items()} if boot else {}
    out = {
        "plan": plan_name,
        "plan_definition": PLANS[plan_name],
        "base_seed": BASE_SEED,
        "versions": {"python": platform.python_version(), "stim": stim.__version__, "ldpc": ldpc.__version__,
                     "numpy": np.__version__, "scipy": scipy.__version__},
        "decoders": {pt["decoder"]: DECODERS[pt["decoder"]] for pt in points},
        "wall_seconds": round(wall, 1),
        "wall_seconds_note": "this invocation only; points listed in points_reused_from_checkpoint were computed earlier",
        "points_reused_from_checkpoint": reused or [],
        "workers": workers,
        "cpu_seconds_workers": round(sum(pt["cpu_seconds"] for pt in points), 1),
        "points": points,
        "analysis": analysis,
    }
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
        fh.write("\n")


# ------------------------------------ validation --------------------------------------
def enumerate_single_faults(code: dict, p: float, cycles: int, basis: str) -> dict:
    """The paper's offline stage, written independently of Stim: every single fault of the
    noisy cycles is propagated by GF(2) linear algebra and reduced to its column
    (detectors, logical observables) -> probability. Used only to cross-check the Stim model.

    basis "Z": X-type faults seen by the Z checks. basis "X": Z-type faults seen by X checks.
    """
    n2, n = code["n2"], code["n"]
    A1, A2, A3 = code["A"]; B1, B2, B3 = code["B"]
    A1T, A2T, A3T = code["AT"]; B1T, B2T, B3T = code["BT"]
    qX, qL, qR, qZ = (o * n2 + np.arange(n2) for o in range(4))
    ops: list[tuple] = []

    def cn(ctrl, targ):
        ops.extend(("CNOT", int(c), int(t)) for c, t in zip(ctrl, targ))

    def one(kind, qubits):
        ops.extend((kind, int(q)) for q in qubits)

    one("PrepX", qX); cn(qR[A1T], qZ); one("IDLE", qL)
    cn(qX, qL[A2]); cn(qR[A3T], qZ)
    cn(qX, qR[B2]); cn(qL[B1T], qZ)
    cn(qX, qR[B1]); cn(qL[B2T], qZ)
    cn(qX, qR[B3]); cn(qL[B3T], qZ)
    cn(qX, qL[A1]); cn(qR[A2T], qZ)
    cn(qX, qL[A3]); one("MeasZ", qZ); one("IDLE", qR)
    one("MeasX", qX); one("PrepZ", qZ); one("IDLE", np.concatenate([qL, qR]))
    full = ops * cycles
    meas, prep = ("MeasZ", "PrepZ") if basis == "Z" else ("MeasX", "PrepX")
    checks = code["hz"] if basis == "Z" else code["hx"]
    logicals = logical_operators(code["hx"], code["hz"]) if basis == "Z" else logical_operators(code["hz"], code["hx"])
    n_meas_before = np.cumsum([0] + [op[0] == meas for op in full])
    cols: dict = {}

    def add(pos: int, flips: list[int], prob: float) -> None:
        state = np.zeros(4 * n2, dtype=np.uint8)
        state[flips] ^= 1
        hist = np.zeros(cycles * n2, dtype=np.uint8)
        j = n_meas_before[pos]
        for op in full[pos:]:
            if op[0] == "CNOT":
                if basis == "Z":
                    state[op[2]] ^= state[op[1]]  # X errors copy control -> target
                else:
                    state[op[1]] ^= state[op[2]]  # Z errors copy target -> control
            elif op[0] in ("PrepX", "PrepZ"):
                state[op[1]] = 0
            elif op[0] == meas:
                hist[j] = state[op[1]]; j += 1
        hist = hist.reshape(cycles, n2)
        data = state[n2:3 * n2]
        det = np.vstack([hist[:1], hist[1:] ^ hist[:-1], ((checks @ data) % 2) ^ hist[-1:]])
        key = (tuple(np.nonzero(det.ravel())[0].tolist()), tuple(np.nonzero((logicals @ data) % 2)[0].tolist()))
        if key[0] or key[1]:
            prev = cols.get(key, 0.0)
            cols[key] = prev * (1 - prob) + prob * (1 - prev)

    for i, op in enumerate(full):
        if op[0] == meas:
            add(i, [op[1]], p)                # flipped outcome = error just before the measurement
        elif op[0] == prep:
            add(i + 1, [op[1]], p)            # orthogonal state prepared
        elif op[0] == "IDLE":
            add(i + 1, [op[1]], 2 * p / 3)    # X or Y (resp. Z or Y) out of X, Y, Z
        elif op[0] == "CNOT":
            for flips in ([op[1]], [op[2]], [op[1], op[2]]):
                add(i + 1, flips, 4 * p / 15)  # 4 of the 15 two-qubit Paulis each
    return cols


def validate() -> dict:
    report = {}
    for name in CODES:
        code = build_code(name)
        params = code_parameters(code)
        assert params["k"] == CODES[name]["k"], (name, params)
        assert params["max_check_weight"] == 6 and params["max_qubit_degree"] == 3
        entry = {"params": params, "d_paper": CODES[name]["d"]}
        cyc = CODES[name]["d"]
        for hc, hs in ((code["hx"], code["hz"]), (code["hz"], code["hx"])):
            logicals = logical_operators(hc, hs)
            assert len(logicals) == params["k"] and not ((hc.astype(int) @ logicals.T) % 2).any()
        if code["n"] <= 144:
            for basis in ("Z", "X"):
                # Noiseless circuit: every detector and observable must be deterministic and 0.
                clean = build_memory_circuit(code, 0.0, 3, basis, "ideal")
                dets, obs = clean.compile_detector_sampler(seed=1).sample(64, separate_observables=True)
                assert not dets.any() and not obs.any()
                for boundary in ("ideal", "noisy"):
                    circ = build_memory_circuit(code, 0.001, cyc, basis, boundary)
                    dem = circ.detector_error_model()  # raises if a detector is not deterministic
                    h, lmat, _ = dem_to_matrices(dem)
                    entry[f"dem_{basis}_{boundary}"] = {
                        "cycles": cyc, "detectors": h.shape[0], "fault_columns": h.shape[1],
                        "max_column_weight": int(h.sum(0).max()), "max_row_weight": int(h.sum(1).max())}
                    # The paper: decoding matrices are (6, 35)-sparse, and for [[144,12,12]]
                    # with 12 cycles have 8785 and 8857 columns (one all-zero column included;
                    # the larger count includes the last Z-check preparation, which only the
                    # paper's extra noiseless cycle can see).
                    assert int(h.sum(0).max()) == 6 and int(h.sum(1).max()) == 35
                    if name == "bb144":
                        assert h.shape[1] == 8784
        if name == "bb72":
            # Stim's detector error model must equal the independent single-fault enumeration:
            # same columns (detectors and observables), same probabilities up to O(p^2).
            for basis in ("Z", "X"):
                p = 0.001
                h, lmat, priors = dem_to_matrices(build_memory_circuit(code, p, 3, basis, "ideal").detector_error_model())
                h, lmat = h.tocsc(), lmat.tocsc()
                stim_cols = {(tuple(sorted(h[:, j].nonzero()[0].tolist())), tuple(sorted(lmat[:, j].nonzero()[0].tolist()))): priors[j]
                             for j in range(h.shape[1])}
                mine = enumerate_single_faults(code, p, 3, basis)
                assert set(stim_cols) == set(mine), (basis, len(stim_cols), len(mine))
                # Probabilities agree to first order in p: the enumeration is linear in p
                # (4p/15 per CNOT fault class), Stim composes the exact depolarizing channel.
                worst = max(abs(stim_cols[key] - mine[key]) / mine[key] for key in mine)
                assert worst < 5 * p, worst
                entry[f"enumeration_check_{basis}"] = {"cycles": 3, "columns": len(mine), "max_relative_probability_difference": worst}
        report[name] = entry
        print(name, json.dumps(entry), flush=True)
    return report


# Pseudo-thresholds p_0 (p_L(p_0) = k p_0) stated in arXiv:2308.07915v2, Table 1.
PAPER_PSEUDO_THRESHOLDS = {"bb72": 0.0048, "bb90": 0.0053, "bb108": 0.0058, "bb144": 0.0065}
# The paper's fit p_L(p) = p^(d'/2) exp(c0 + c1 p + c2 p^2): (d', c0, c1, c2) from its
# Table 1 (upper bound d' on the circuit-level distance) and its supplementary fit table.
PAPER_FIT = {"bb72": (6, 11.09, 365.6, -16088.0), "bb90": (8, 15.08, 524.8, -12670.0),
             "bb108": (8, 13.91, 895.0, -46137.0), "bb144": (10, 18.04, 1337.0, -96007.0)}


def paper_fit(code: str, p: float) -> float:
    d, c0, c1, c2 = PAPER_FIT[code]
    return p ** (d / 2) * math.exp(c0 + c1 * p + c2 * p * p)


def paper_fit_break_even(code: str) -> float:
    """p where the paper's fit equals k p, by bisection on [0.2%, 0.9%]."""
    k, lo, hi = CODES[code]["k"], 0.002, 0.009
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if paper_fit(code, mid) < k * mid else (lo, mid)
    return lo
TARGET = 0.008  # PHYS-0001.M2: p_th >= 0.8%


def bundle(paths: dict, out_path: str) -> None:
    """One results file: the raw runs plus the numbers the conclusion rests on."""
    runs = {}
    for name, path in paths.items():
        with open(path, encoding="utf-8") as fh:
            runs[name] = json.load(fh)
        runs[name]["analysis"] = {g: analyze(pts) for g, pts in grouped(runs[name]["points"]).items()}

    keep = ("estimate", "estimate_note", "ci95", "fraction_draws_above_grid", "fraction_draws_below_grid",
            "fraction_draws_with_several_sign_changes")

    def pick(analysis: dict, prefix: str) -> dict:
        return {key[len(prefix):]: {k2: v[k2] for k2 in keep} for key, v in analysis.items() if key.startswith(prefix)}

    headline: dict = {"target_threshold": TARGET}
    main_series = [g for g in runs["main"]["analysis"] if g.startswith("Z-basis memory")]
    assert len(main_series) == 1
    an = runs["main"]["analysis"][main_series[0]]
    codes = sorted({pt["code"] for pt in runs["main"]["points"]}, key=lambda c: CODES[c]["n"])
    primary = f"{codes[0]}:{codes[-1]}"  # smallest against largest code
    cr = pick(an, "crossing:")
    ratios = {key.split(":", 1)[1].split("@")[0]: v for key, v in an.items()
              if key.startswith("log_ratio") and key.endswith(f"@{TARGET:g}")}
    headline["main"] = {
        "series": main_series[0],
        "primary_pair": primary,
        "primary_crossing": cr[primary],
        "crossings_all_pairs": cr,
        "crossings_per_logical_qubit": pick(an, "crossing_per_logical_qubit:"),
        "p_cycle_at_target": {pt["code"]: {"p_cycle": pt["p_cycle"], "wilson95": pt["p_cycle_wilson95"], "failures": pt["failures"], "shots": pt["shots"]}
                              for pt in runs["main"]["points"] if pt["p"] == TARGET},
        "ln_ratio_larger_over_smaller_at_target": ratios,
        "ln_ratio_primary_pair_by_p": {key.split("@")[1]: v for key, v in an.items() if key.startswith(f"log_ratio:{primary}@")},
        "pseudo_thresholds_kp_Z_memory_only": pick(an, "pseudo_threshold_kp:"),
    }
    pc = cr[primary]
    # Certified: in at least 97.5% of bootstrap draws the largest code beats the smallest one
    # at every simulated p up to the target (no crossing below the target).
    headline["certifies_target"] = bool(pc["fraction_draws_above_grid"] >= 0.975)
    # Not certified, and contradicted at these sizes: the 97.5th percentile of the crossing
    # lies inside the grid, below the target.
    headline["crossing_below_target_with_95_confidence"] = bool(pc["ci95"][1] is not None and pc["ci95"][1] < TARGET)
    if "joint" in runs:
        jn = runs["joint"]["analysis"]
        both = [g for g in jn if g.startswith("both error types")]
        assert len(both) == 1
        pj = pick(jn[both[0]], "pseudo_threshold_kp:")
        for c, v in pj.items():
            v["paper_table_1"] = PAPER_PSEUDO_THRESHOLDS.get(c)
            v["paper_fit_formula_break_even"] = paper_fit_break_even(c)
        headline["joint"] = {"series": both[0], "crossings": pick(jn[both[0]], "crossing:"), "pseudo_thresholds_kp": pj,
                             "p_cycle_measured_and_paper_fit": [
                                 {"code": pt["code"], "p": pt["p"], "measured": pt["p_cycle"], "wilson95": pt["p_cycle_wilson95"],
                                  "paper_fit": paper_fit(pt["code"], pt["p"])}
                                 for pt in runs["joint"]["points"] if pt["basis"] == "XZ"],
                             "per_basis_crossings": {g.split(";")[0]: pick(a, "crossing:") for g, a in jn.items() if g != both[0]}}
    if "decoder" in runs:
        rows = {}
        for pt in runs["decoder"]["points"]:
            rows.setdefault(f"{pt['code']}@{pt['p']:g}", {})[pt["decoder"]] = {
                "failures": pt["failures"], "shots": pt["shots"], "p_cycle": pt["p_cycle"], "p_cycle_wilson95": pt["p_cycle_wilson95"]}
        # The baseline decoder on the same [[144,12,12]] samples: plan "main" used the same
        # seeds and chunks, so its points are those samples whenever the shot counts agree.
        dec_pts = list(runs["decoder"]["points"])
        have = {(pt["code"], pt["p"], pt["decoder"]): pt["shots"] for pt in dec_pts}
        for pt in runs["main"]["points"]:
            other = have.get((pt["code"], pt["p"], "bposd_cs7_iter1000"))
            if other == pt["shots"] and (pt["code"], pt["p"], pt["decoder"]) not in have:
                dec_pts.append(pt)
                rows.setdefault(f"{pt['code']}@{pt['p']:g}", {})[pt["decoder"]] = {
                    "failures": pt["failures"], "shots": pt["shots"], "p_cycle": pt["p_cycle"],
                    "p_cycle_wilson95": pt["p_cycle_wilson95"], "taken_from_plan_main_same_samples": True}
        headline["decoder_sensitivity_same_samples"] = rows
        # Crossing of the smallest and largest code for each decoder available on both.
        headline["decoder_crossings_same_samples"] = {}
        for g, pts in grouped(dec_pts).items():
            a = analyze(pts)
            if any(key.startswith("crossing:") for key in a):
                headline["decoder_crossings_same_samples"][g.split("decoder=")[1]] = pick(a, "crossing:")
    if "repro_check" in runs:
        checks = []
        for got in runs["repro_check"]["points"]:
            ref = [pt for pt in runs["main"]["points"] if pt["code"] == got["code"] and pt["p"] == got["p"]][0]
            checks.append({"code": got["code"], "p": got["p"], "main": [ref["failures"], ref["shots"]],
                           "rerun": [got["failures"], got["shots"]],
                           "identical": ref["failures"] == got["failures"] and ref["shots"] == got["shots"]})
        headline["repro_check"] = {"points": checks, "all_identical": all(c["identical"] for c in checks)}
    out = {"headline": headline,
           "compute": {name: {"wall_seconds": r["wall_seconds"], "workers": r["workers"], "cpu_seconds_workers": r["cpu_seconds_workers"]}
                       for name, r in runs.items()},
           "runs": runs}
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
        fh.write("\n")
    print(json.dumps(headline, indent=1))
    print(f"wrote {out_path}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validate")
    r = sub.add_parser("run")
    r.add_argument("--plan", required=True, choices=sorted(PLANS))
    r.add_argument("--out", required=True)
    r.add_argument("--workers", type=int, default=4)
    r.add_argument("--resume", default="", help="earlier results file whose complete points are reused")
    a = sub.add_parser("analyze")
    a.add_argument("results")
    b = sub.add_parser("bundle", help="merge run files into results.json: bundle --out results.json main=a.json joint=b.json ...")
    b.add_argument("--out", required=True)
    b.add_argument("runs", nargs="+", help="name=path, names among main, joint, decoder, repro_check")
    al = sub.add_parser("all", help="validate, run every plan and write results.json (about 0.8 CPU-hours)")
    al.add_argument("--outdir", default=".")
    al.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()
    if args.cmd == "validate":
        validate()
    elif args.cmd == "run":
        run_plan(args.plan, args.out, args.workers, args.resume)
    elif args.cmd == "bundle":
        bundle(dict(item.split("=", 1) for item in args.runs), args.out)
    elif args.cmd == "all":
        validate()
        paths = {}
        for name in ("main", "joint", "decoder", "repro_check"):
            paths[name] = os.path.join(args.outdir, f"results-{name}.json")
            run_plan(name, paths[name], args.workers)
        bundle(paths, os.path.join(args.outdir, "results.json"))
    else:
        with open(args.results, encoding="utf-8") as fh:
            data = json.load(fh)
        print(json.dumps({g: analyze(pts) for g, pts in grouped(data["points"]).items()}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
