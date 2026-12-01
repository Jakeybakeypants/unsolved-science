def run_stage(stage_cut):
    feed_co2 = 0.15
    pressure_ratio = 0.05
    selectivity = 20.0
    retentate_flow = 1.0 - stage_cut

    def fluxes(permeate_co2):
        retentate_co2 = (feed_co2 - stage_cut * permeate_co2) / retentate_flow
        co2 = selectivity * (retentate_co2 - pressure_ratio * permeate_co2)
        n2 = (1.0 - retentate_co2) - pressure_ratio * (1.0 - permeate_co2)
        return retentate_co2, co2, n2

    low = 0.0
    high = min(1.0, feed_co2 / (stage_cut + retentate_flow * pressure_ratio))
    for _ in range(70):
        y = (low + high) / 2.0
        _, j_co2, j_n2 = fluxes(y)
        if j_co2 - y * (j_co2 + j_n2) > 0.0:
            low = y
        else:
            high = y

    y = (low + high) / 2.0
    x, j_co2, j_n2 = fluxes(y)
    area = stage_cut / (j_co2 + j_n2)
    captured_co2 = area * j_co2
    captured_n2 = area * j_n2
    assert 0.0 < x < y < 1.0 and min(j_co2, j_n2) > 0.0 and area > 0.0
    assert abs(captured_co2 - stage_cut * y) < 1e-12
    assert abs(captured_co2 + retentate_flow * x - feed_co2) < 1e-12
    assert abs(captured_n2 + retentate_flow * (1.0 - x) - (1.0 - feed_co2)) < 1e-12
    return y, captured_co2 / feed_co2, captured_co2, area


baseline = run_stage(0.40)
candidate = run_stage(0.02)
for label, (purity, recovery, capture, area) in [('Baseline', baseline), ('Candidate', candidate)]:
    print(f'{label}: CO2 purity={purity:.2%}, CO2 recovery={recovery:.2%}, captured CO2={capture:.6f} mol per mol feed, normalized area={area:.6f}')
print(f'Purity gain: {(candidate[0] - baseline[0]) * 100:.2f} percentage points')
print(f'CO2 capture lost relative to baseline: {1.0 - candidate[2] / baseline[2]:.2%}')
print('Illustrative purity-only check:', candidate[0] > baseline[0])
print('Illustrative purity check with 80% recovery floor:', candidate[0] > baseline[0] and candidate[1] >= 0.80)
assert candidate[0] > baseline[0] and candidate[1] < 0.10 < 0.80 < baseline[1]
