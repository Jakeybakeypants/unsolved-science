from math import exp, log


def label_fraction(t, k_deacyl, k_protein):
    return exp(-(k_deacyl + k_protein) * t)


def cohort_fraction(t, k_protein):
    return exp(-k_protein * t)


def main():
    fast = (0.09, 0.01)
    slow = (0.01, 0.09)
    times = range(0, 61, 5)
    max_gap = max(abs(label_fraction(t, *fast) - label_fraction(t, *slow)) for t in times)
    half_lives = [log(2) / rates[0] for rates in (fast, slow)]
    cohort_at_60 = [cohort_fraction(60, rates[1]) for rates in (fast, slow)]
    label_at_60 = label_fraction(60, *fast)
    assert max_gap < 1e-14
    assert half_lives[1] / half_lives[0] > 8.99
    assert cohort_at_60[0] / cohort_at_60[1] > 120
    print(f'Maximum label-fraction gap across 13 time points: {max_gap:.3g}')
    print(f'Label fraction at 60 min in both models: {label_at_60:.6f}')
    print(f'Deacylation half-lives: {half_lives[0]:.2f} vs {half_lives[1]:.2f} min ({half_lives[1] / half_lives[0]:.1f}-fold)')
    print(f'Original protein cohort remaining at 60 min: {cohort_at_60[0]:.6f} vs {cohort_at_60[1]:.6f}')
    print('Label loss identifies only the sum of the two rates, even with noiseless continuous sampling.')


if __name__ == '__main__':
    main()
