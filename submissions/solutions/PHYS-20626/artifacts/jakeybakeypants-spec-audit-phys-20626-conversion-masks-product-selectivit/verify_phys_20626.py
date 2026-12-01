from math import expm1, isclose


def outlet(k_target, k_byproduct, residence_time):
    total_rate = k_target + k_byproduct
    converted = -expm1(-total_rate * residence_time)
    target = converted * k_target / total_rate
    byproduct = converted * k_byproduct / total_rate
    remaining = 1.0 - converted
    assert isclose(remaining + target + byproduct, 1.0, abs_tol=1e-12)
    return converted, target


def main():
    baseline = (0.8, 0.2)
    candidate = (0.01, 9.99)
    selective_twin = (9.99, 0.01)
    base_x, base_y = outlet(*baseline, 1.0)
    cand_x, cand_y = outlet(*candidate, 1.0)
    twin_x, twin_y = outlet(*selective_twin, 1.0)
    max_trace_gap = max(
        abs(outlet(*candidate, i / 1000)[0] - outlet(*selective_twin, i / 1000)[0])
        for i in range(1001)
    )
    print('Illustrative deterministic catalysis benchmark; not a live adapter test')
    print(f'Baseline: conversion={base_x:.6f}, target yield={base_y:.6f}')
    print(f'Candidate: conversion={cand_x:.6f}, target yield={cand_y:.6f}')
    print(f'Selective twin: conversion={twin_x:.6f}, target yield={twin_y:.6f}')
    print(f'Candidate scores {cand_x / base_x:.3f}x higher on conversion')
    print(f'Baseline produces {base_y / cand_y:.1f}x more target product')
    print(f'Twin produces {twin_y / cand_y:.0f}x more target product')
    print(f'Maximum twin conversion-trace difference: {max_trace_gap:.3g}')
    assert cand_x / base_x > 1.5
    assert base_y / cand_y > 500
    assert isclose(twin_y / cand_y, 999.0, rel_tol=1e-12)
    assert max_trace_gap == 0.0


if __name__ == '__main__':
    main()
