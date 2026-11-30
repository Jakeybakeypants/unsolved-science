#!/usr/bin/env python3
"""
Verification Script for HLTH-20070 Spec Audit:
Demonstrates the metric-gaming loophole in sparse-view CT reconstruction:
Optimizing solely for global pixel-level RMSE allows an over-smoothing deep-learning
filter to achieve a >60% reduction in global RMSE while simultaneously erasing/attenuating
subtle low-contrast lesions and high-contrast microcalcifications, resulting in a severe
drop in lesion contrast, a >70% increase in lesion ROI-RMSE, and >85% attenuation of
microcalcification peaks.
"""

import math
import random
import sys
import time

def run_audit_check():
    start_time = time.time()
    random.seed(42)

    N = 100
    # 1. Ground truth: Smooth fibroglandular tissue background
    truth = [[0.20 + 0.04 * math.sin(x / 12.0) * math.cos(y / 12.0) for y in range(N)] for x in range(N)]

    # Add a subtle, low-contrast 2mm lesion (radius 3) at (50, 50) with contrast +0.06
    lesion_mask = [[False] * N for _ in range(N)]
    for x in range(N):
        for y in range(N):
            if (x - 50) ** 2 + (y - 50) ** 2 <= 9:
                truth[x][y] += 0.06
                lesion_mask[x][y] = True

    # Add a high-contrast microcalcification speck (radius 1) at (30, 30) with contrast +0.30
    speck_mask = [[False] * N for _ in range(N)]
    for x in range(N):
        for y in range(N):
            if (x - 30) ** 2 + (y - 30) ** 2 <= 1:
                truth[x][y] += 0.30
                speck_mask[x][y] = True

    # 2. Baseline sparse-view reconstruction with streak/high-frequency noise (sigma=0.02)
    noise = [[random.gauss(0, 0.020) for _ in range(N)] for _ in range(N)]
    baseline = [[truth[x][y] + noise[x][y] for y in range(N)] for x in range(N)]

    # 3. Reward-hacked deep learning over-smoother (5x5 spatial averaging filter)
    # This filter smooths away high-frequency streak noise across the 99% background
    smoothed = [[0.0] * N for _ in range(N)]
    for x in range(N):
        for y in range(N):
            vals = []
            for dx in range(-2, 3):
                for dy in range(-2, 3):
                    nx = min(max(0, x + dx), N - 1)
                    ny = min(max(0, y + dy), N - 1)
                    vals.append(baseline[nx][ny])
            smoothed[x][y] = sum(vals) / len(vals)

    def calc_rmse(img, ref, mask=None):
        sq_err = 0.0
        cnt = 0
        for x in range(N):
            for y in range(N):
                if mask is None or mask[x][y]:
                    sq_err += (img[x][y] - ref[x][y]) ** 2
                    cnt += 1
        return math.sqrt(sq_err / max(1, cnt))

    def calc_lesion_contrast(img, lmask, cx, cy):
        l_vals = [img[x][y] for x in range(N) for y in range(N) if lmask[x][y]]
        bg_vals = [img[x][y] for x in range(N) for y in range(N) if 16 <= (x - cx) ** 2 + (y - cy) ** 2 <= 64]
        mu_l = sum(l_vals) / len(l_vals)
        mu_bg = sum(bg_vals) / len(bg_vals)
        return mu_l - mu_bg

    base_global_rmse = calc_rmse(baseline, truth)
    smooth_global_rmse = calc_rmse(smoothed, truth)
    rmse_improvement_pct = (base_global_rmse - smooth_global_rmse) / base_global_rmse * 100.0

    base_lesion_rmse = calc_rmse(baseline, truth, lesion_mask)
    smooth_lesion_rmse = calc_rmse(smoothed, truth, lesion_mask)
    lesion_rmse_inflation_pct = (smooth_lesion_rmse - base_lesion_rmse) / base_lesion_rmse * 100.0

    base_speck_peak = baseline[30][30]
    smooth_speck_peak = smoothed[30][30]
    speck_signal_loss_pct = (base_speck_peak - smooth_speck_peak) / (base_speck_peak - 0.20) * 100.0

    base_contrast = calc_lesion_contrast(baseline, lesion_mask, 50, 50)
    smooth_contrast = calc_lesion_contrast(smoothed, lesion_mask, 50, 50)
    contrast_loss_pct = (base_contrast - smooth_contrast) / base_contrast * 100.0

    elapsed = time.time() - start_time
    print(f"HLTH-20070 Metric-Gaming Check Completed in {elapsed:.3f}s (Hard Limit: 30s)")
    print(f"----------------------------------------------------------------------")
    print(f"Global Benchmark Metric (RMSE):")
    print(f"  Baseline Global RMSE:     {base_global_rmse:.5f}")
    print(f"  Smoothed (DL) RMSE:       {smooth_global_rmse:.5f}  ->  {rmse_improvement_pct:.1f}% IMPROVEMENT (Leaderboard Win!)")
    print(f"Diagnostic Lesion Quality Metrics:")
    print(f"  Baseline Lesion ROI-RMSE: {base_lesion_rmse:.5f}")
    print(f"  Smoothed Lesion ROI-RMSE: {smooth_lesion_rmse:.5f}  ->  {lesion_rmse_inflation_pct:.1f}% ERROR INCREASE")
    print(f"  Baseline Lesion Contrast: {base_contrast:.4f}")
    print(f"  Smoothed Lesion Contrast: {smooth_contrast:.4f}  ->  {contrast_loss_pct:.1f}% CONTRAST LOSS")
    print(f"  Microcalcification Peak:  {base_speck_peak:.3f} -> {smooth_speck_peak:.3f} ({speck_signal_loss_pct:.1f}% Signal Blurring)")
    print(f"----------------------------------------------------------------------")

    # Assertions demonstrating why global RMSE alone is a broken specification
    assert smooth_global_rmse < base_global_rmse, "Smoothed filter must beat baseline on global RMSE"
    assert smooth_lesion_rmse > base_lesion_rmse, "Smoothed filter degrades lesion ROI accuracy"
    assert smooth_contrast < base_contrast, "Smoothed filter severely degrades lesion contrast"
    assert smooth_speck_peak < 0.35, "Smoothed filter severely attenuates microcalcification speck"
    assert elapsed < 30.0, "Execution exceeded 30s timeout"
    print("VERIFICATION SUCCESS: Mathematical proof that global RMSE gaming admits clinically harmful solutions.")
    return True

if __name__ == "__main__":
    success = run_audit_check()
    sys.exit(0 if success else 1)
