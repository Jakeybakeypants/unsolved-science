from math import fsum, isclose

AREA_M2 = 15.0
DENSITY_KG_M3 = 1.225
RATED_W = 8000.0
HOURS_PER_YEAR = 8760
SPEEDS = (4, 8, 12)
BASELINE_CP = {4: 0.30, 8: 0.25, 12: 0.43}
CANDIDATE_CP = {4: 0.40, 8: 0.44, 12: 0.28}


def power_w(speed, curve):
    cp = curve[speed]
    assert 0.0 <= cp <= 16.0 / 27.0
    return min(RATED_W, 0.5 * DENSITY_KG_M3 * AREA_M2 * speed**3 * cp)


def annual_kwh(histogram, curve):
    total = sum(histogram)
    mean_w = fsum(n * power_w(v, curve) for v, n in zip(SPEEDS, histogram)) / total
    return mean_w * HOURS_PER_YEAR / 1000.0


def main():
    # Each count represents the same number of hours. The turbine curves and
    # baseline stay fixed; only the wind-speed frequencies change.
    narrow = (1, 18, 1)
    broad = (9, 2, 9)
    assert sum(narrow) == sum(broad) == 20
    assert all(n > 0 for histogram in (narrow, broad) for n in histogram)
    for name, curve in (('baseline', BASELINE_CP), ('candidate', CANDIDATE_CP)):
        powers = [power_w(v, curve) for v in SPEEDS]
        assert 0.0 < powers[0] < powers[1] < powers[2] <= RATED_W
        print(f'{name} power at 4, 8, 12 m/s (W): ' + ', '.join(f'{p:.2f}' for p in powers))
    gains = []
    for name, histogram in (('narrow', narrow), ('broad', broad)):
        mean_speed = fsum(v * n for v, n in zip(SPEEDS, histogram)) / sum(histogram)
        assert isclose(mean_speed, 8.0)
        baseline = annual_kwh(histogram, BASELINE_CP)
        candidate = annual_kwh(histogram, CANDIDATE_CP)
        gain = 100.0 * (candidate / baseline - 1.0)
        gains.append(gain)
        print(f'{name}: mean wind={mean_speed:.1f} m/s, baseline={baseline:.2f} kWh/year, candidate={candidate:.2f} kWh/year, change={gain:+.2f}%')
    assert gains[0] > 48.0 and gains[1] < -29.0
    print('Rank reversal: the same candidate beats the same baseline under one deterministic wind regime and loses under the other.')


if __name__ == '__main__':
    main()
