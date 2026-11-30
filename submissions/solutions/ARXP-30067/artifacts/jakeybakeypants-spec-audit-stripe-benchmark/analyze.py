#!/usr/bin/env python3
"""Combine results_*.json with exact_values.json: Wilson CIs, z-scores vs the
L -> infinity percolation predictions, and weighted finite-size fits
p(L) = p_inf + a L^-w for w = 1 and w = 2 (fits over all L, and over L >= 32)."""
import json, math
import numpy as np

ex = json.load(open('exact_values.json'))
target = {('free', 'p_stripe'): float(ex['free_stripe_closed_form']),
          ('periodic', 'p_stripe'): float(ex['periodic_P0_straight_stripe']),
          ('periodic', 'p_diag'): float(ex['periodic_P1_diagonal_11'])}

def fit(Ls, ps, ns, w):
    Ls = np.array(Ls, float); ps = np.array(ps); ns = np.array(ns, float)
    var = np.maximum(ps * (1 - ps), 1e-4) / ns
    X = np.vstack([np.ones_like(Ls), Ls ** -w]).T; W = np.diag(1 / var)
    C = np.linalg.inv(X.T @ W @ X); b = C @ X.T @ W @ ps
    chi2 = float(((ps - X @ b) ** 2 / var).sum())
    return {'p_inf': float(b[0]), 'p_inf_se': float(math.sqrt(C[0, 0])), 'a': float(b[1]),
            'chi2': chi2, 'dof': len(Ls) - 2, 'L_used': [int(x) for x in Ls]}

out = {'exact': ex, 'by_L': [], 'fits': {}}
for bc in ('periodic', 'free'):
    res = json.load(open(f'results_{bc}.json'))
    for qty in (['p_stripe', 'p_diag'] if bc == 'periodic' else ['p_stripe']):
        t = target[(bc, qty)]
        Ls, ps, ns = [], [], []
        for r in res:
            p, n = r[qty], r['runs']
            se = math.sqrt(p * (1 - p) / n)
            out['by_L'].append({'bc': bc, 'quantity': qty, 'L': r['L'], 'runs': n, 'p': round(p, 5),
                                'wilson95': [round(x, 5) for x in r[qty + '_wilson95']],
                                'target_L_inf': t, 'z_vs_target': round((p - t) / se, 2) if se > 0 else None})
            Ls.append(r['L']); ps.append(p); ns.append(n)
        f = {}
        for w in (1, 2):
            for lo in (16, 32):
                sel = [i for i, L in enumerate(Ls) if L >= lo]
                if len(sel) >= 3:
                    g = fit([Ls[i] for i in sel], [ps[i] for i in sel], [ns[i] for i in sel], w)
                    g['z_vs_target'] = round((g['p_inf'] - t) / g['p_inf_se'], 2)
                    f[f'w={w},L>={lo}'] = g
        out['fits'][f'{bc}:{qty}'] = f
    for r in res:
        out.setdefault('diagnostics', []).append({k: r[k] for k in (
            'L', 'bc', 'runs', 'final_counts', 'frozen_runs_by_final_topology', 'stripe_topology_not_yet_frozen',
            'final_differs_from_checkpoint', 'checkpoint_counts', 'median_freeze_time_over_L2', 'mean_flips_per_run', 'seconds')})
json.dump(out, open('summary.json', 'w'), indent=1)
for b in out['by_L']: print(b)
for k, v in out['fits'].items():
    for kk, g in v.items(): print(k, kk, {x: (round(y, 4) if isinstance(y, float) else y) for x, y in g.items()})
