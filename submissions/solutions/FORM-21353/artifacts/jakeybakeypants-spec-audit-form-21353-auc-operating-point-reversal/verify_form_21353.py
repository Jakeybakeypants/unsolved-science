from fractions import Fraction


def auc(genuine, impostor):
    wins = sum(2 * (g > i) + (g == i) for g in genuine for i in impostor)
    return Fraction(wins, 2 * len(genuine) * len(impostor))


def best_tar(genuine, impostor, far_cap):
    thresholds = set(genuine + impostor)
    thresholds.add(max(thresholds) + 1)
    return max(
        Fraction(sum(g >= threshold for g in genuine), len(genuine))
        for threshold in thresholds
        if Fraction(sum(i >= threshold for i in impostor), len(impostor)) <= far_cap
    )


# Each pair shares a probe. Gallery coordinates yield the two exact scores.
baseline_genuine = [80] * 8 + [20] * 2
baseline_impostor = [90] + [50] * 99
expanded_genuine = [80] * 7 + [65] * 3
expanded_impostor = [85] * 2 + [50] * 98
baseline_probe = (1,)
expanded_probe = (1, 1)


def scores(baseline, expanded):
    galleries = [(old, new - old) for old, new in zip(baseline, expanded, strict=True)]
    return (
        [sum(p * x for p, x in zip(baseline_probe, gallery[:1])) for gallery in galleries],
        [sum(p * x for p, x in zip(expanded_probe, gallery)) for gallery in galleries],
    )


def main():
    genuine_before, genuine_after = scores(baseline_genuine, expanded_genuine)
    impostor_before, impostor_after = scores(baseline_impostor, expanded_impostor)
    cap = Fraction(1, 100)
    auc_before = auc(genuine_before, impostor_before)
    auc_after = auc(genuine_after, impostor_after)
    tar_before = best_tar(genuine_before, impostor_before, cap)
    tar_after = best_tar(genuine_after, impostor_after, cap)
    assert (auc_before, auc_after) == (Fraction(99, 125), Fraction(49, 50))
    assert (tar_before, tar_after) == (Fraction(4, 5), Fraction(0))
    print(f'Exact ROC AUC: {auc_before} -> {auc_after} (gain {auc_after - auc_before})')
    print(f'Best true-accept rate at false-accept rate <= 1%: {tar_before} -> {tar_after} (change {tar_after - tar_before})')


if __name__ == '__main__':
    main()
