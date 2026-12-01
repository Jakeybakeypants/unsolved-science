from fractions import Fraction


def metrics(groups):
    # Each row gives true positives, false negatives, false positives, true negatives.
    totals = [sum(row) for row in groups]
    selection = [Fraction(tp + fp, n) for (tp, fn, fp, tn), n in zip(groups, totals)]
    tpr = [Fraction(tp, tp + fn) for tp, fn, fp, tn in groups]
    fpr = [Fraction(fp, fp + tn) for tp, fn, fp, tn in groups]
    accuracy = Fraction(sum(tp + tn for tp, fn, fp, tn in groups), sum(totals))
    return accuracy, abs(selection[0] - selection[1]), abs(tpr[0] - tpr[1]), abs(fpr[0] - fpr[1])


def main():
    policies = {
        'Equal selection rates': ((50, 30, 0, 20), (20, 0, 30, 50)),
        'Equal conditional error rates': ((56, 24, 6, 14), (14, 6, 24, 56)),
    }
    for groups in policies.values():
        assert tuple((tp + fn, fp + tn) for tp, fn, fp, tn in groups) == ((80, 20), (20, 80))
    results = {name: metrics(groups) for name, groups in policies.items()}
    assert results['Equal selection rates'] == (Fraction(7, 10), 0, Fraction(3, 8), Fraction(3, 8))
    assert results['Equal conditional error rates'] == (Fraction(7, 10), Fraction(6, 25), 0, 0)
    for name, (accuracy, selection_gap, tpr_gap, fpr_gap) in results.items():
        print(f'{name}: accuracy={accuracy:.1%}, selection gap={100 * selection_gap:.1f} pp, TPR gap={100 * tpr_gap:.1f} pp, FPR gap={100 * fpr_gap:.1f} pp')
    print('At identical accuracy, selection-rate parity and equalized odds rank the policies in opposite order.')


if __name__ == '__main__':
    main()
