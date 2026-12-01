from math import isclose
from statistics import fmean, pstdev


def periodic_gaps(centers, period):
    return [right - left for left, right in zip(centers, centers[1:])] + [
        period - centers[-1] + centers[0]
    ]


def measure(gaps, target_pitch, diameter):
    centers = [0]
    for gap in gaps[:-1]:
        centers.append(centers[-1] + gap)
    measured = periodic_gaps(centers, sum(gaps))
    assert min(measured) >= diameter
    mean_pitch = fmean(measured)
    return abs(mean_pitch - target_pitch), pstdev(measured) / mean_pitch


def main():
    target_pitch = 10
    diameter = 4
    baseline_error, baseline_cv = measure([10] * 90 + [11] * 10, target_pitch, diameter)
    clustered_error, clustered_cv = measure([5, 15] * 50, target_pitch, diameter)
    uniform_error, uniform_cv = measure([10] * 100, target_pitch, diameter)
    for label, error, cv in (
        ('Nearly uniform baseline', baseline_error, baseline_cv),
        ('Separated pairs', clustered_error, clustered_cv),
        ('Uniform reference', uniform_error, uniform_cv),
    ):
        print(f'{label}: mean pitch error = {error:.3f}, gap CV = {cv:.5f}')
    assert clustered_error == uniform_error == 0
    assert isclose(baseline_error, 0.1)
    assert uniform_cv == 0
    assert clustered_cv > 16 * baseline_cv
    print(f'Mean pitch ranks the paired train above the baseline despite {clustered_cv / baseline_cv:.2f}x greater gap CV.')
    print('For N particles in a periodic interval of length L, the gaps sum to L, so mean pitch is always L/N.')


if __name__ == '__main__':
    main()
