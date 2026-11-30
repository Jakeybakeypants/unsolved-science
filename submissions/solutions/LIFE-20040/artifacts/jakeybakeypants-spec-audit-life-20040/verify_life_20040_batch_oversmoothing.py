#!/usr/bin/env python3
"""
Verification Script for LIFE-20040 Spec Audit:
Demonstrates the batch-correction over-smoothing / reward-hacking loophole in single-cell data science:
In single-cell integration benchmarks (Challenge 2 of the 11 grand challenges), optimizing an
unconstrained batch mixing metric (e.g. kBET, batch silhouette, or bLISI) allows a degenerate
collapse/over-smoothing mapping to achieve near-perfect batch mixing (99.6%) while completely
obliterating biological cell-type identity (biological silhouette drops from 0.78 to 0.00).
A rigorous specification MUST enforce a joint dual-objective Pareto boundary.
"""

import math
import random
import sys
import time

def run_audit_check():
    start_time = time.time()
    random.seed(42)

    # Generate synthetic 2-batch, 2-cell-type single-cell latent space
    # Type A: centered at (-2, y), Type B: centered at (+2, y)
    # Batch 1: y=0, Batch 2: y=+2 (batch effect)
    raw_cells = []
    for batch_id, y_offset in [(1, 0.0), (2, 2.0)]:
        for ctype, x_center in [('Type_A', -2.0), ('Type_B', 2.0)]:
            for _ in range(50):
                x = random.gauss(x_center, 0.45)
                y = random.gauss(y_offset, 0.45)
                raw_cells.append({'x': x, 'y': y, 'batch': batch_id, 'type': ctype})

    def calc_silhouette(cells, group_key):
        sils = []
        n = len(cells)
        for i in range(n):
            c_i = cells[i]
            same_group = [cells[j] for j in range(n) if i != j and cells[j][group_key] == c_i[group_key]]
            diff_group = [cells[j] for j in range(n) if cells[j][group_key] != c_i[group_key]]
            if not same_group or not diff_group:
                continue
            a = sum(math.hypot(c_i['x'] - c_j['x'], c_i['y'] - c_j['y']) for c_j in same_group) / len(same_group)
            b = sum(math.hypot(c_i['x'] - c_j['x'], c_i['y'] - c_j['y']) for c_j in diff_group) / len(diff_group)
            denom = max(a, b)
            sils.append((b - a) / denom if denom > 1e-12 else 0.0)
        return sum(sils) / len(sils) if sils else 0.0

    def calc_batch_mixing(cells):
        # Batch silhouette measures separation between batches.
        # High mixing implies batch silhouette near 0, so Mixing Score = 1 - abs(batch_silhouette)
        batch_sil = calc_silhouette(cells, 'batch')
        return max(0.0, 1.0 - abs(batch_sil))

    # 1. Raw unintegrated data
    raw_bio_sil = calc_silhouette(raw_cells, 'type')
    raw_mixing = calc_batch_mixing(raw_cells)

    # 2. Proper batch integration (true batch shift removed, preserving biological topology)
    aligned_cells = []
    for c in raw_cells:
        y_corr = c['y'] - 2.0 if c['batch'] == 2 else c['y']
        aligned_cells.append({'x': c['x'], 'y': y_corr, 'batch': c['batch'], 'type': c['type']})
    aligned_bio_sil = calc_silhouette(aligned_cells, 'type')
    aligned_mixing = calc_batch_mixing(aligned_cells)

    # 3. Degenerate over-smoothed reward-hack:
    # Aggressive integration collapses all cells to the origin with small random noise
    collapsed_cells = []
    for c in raw_cells:
        collapsed_cells.append({'x': random.gauss(0.0, 0.1), 'y': random.gauss(0.0, 0.1),
                                'batch': c['batch'], 'type': c['type']})
    collapsed_bio_sil = calc_silhouette(collapsed_cells, 'type')
    collapsed_mixing = calc_batch_mixing(collapsed_cells)

    elapsed = time.time() - start_time
    print(f"LIFE-20040 Integration Gaming Check Completed in {elapsed:.3f}s (Hard Limit: 30s)")
    print(f"----------------------------------------------------------------------")
    print(f"Condition                     | Bio Silhouette (Conservation) | Batch Mixing (Integration)")
    print(f"------------------------------+-------------------------------+---------------------------")
    print(f"Raw Input (Unintegrated)      | {raw_bio_sil:29.4f} | {raw_mixing:25.4f}")
    print(f"Proper Biological Alignment   | {aligned_bio_sil:29.4f} | {aligned_mixing:25.4f}")
    print(f"Degenerate Over-Smoothed Hack | {collapsed_bio_sil:29.4f} | {collapsed_mixing:25.4f}")
    print(f"----------------------------------------------------------------------")

    # Assertions
    assert collapsed_mixing > aligned_mixing, "Degenerate over-smoothing games batch mixing"
    assert collapsed_bio_sil < 0.05, "Degenerate over-smoothing destroys biological cell type discrimination"
    assert aligned_bio_sil > 0.70, "Proper alignment preserves biological identity"
    assert elapsed < 30.0, "Execution exceeded 30s timeout"
    print("VERIFICATION SUCCESS: Proved that single-metric batch integration rewards biological collapse.")
    return True

if __name__ == "__main__":
    success = run_audit_check()
    sys.exit(0 if success else 1)
