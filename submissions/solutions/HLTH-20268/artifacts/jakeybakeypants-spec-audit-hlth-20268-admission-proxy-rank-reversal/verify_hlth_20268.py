from fractions import Fraction


def auc(rows, score_column, outcome_column):
    positives = [0, 0]
    negatives = [0, 0]
    for row in rows:
        counts = positives if row[outcome_column] else negatives
        counts[row[score_column]] += row[4]
    wins = positives[1] * negatives[0]
    ties = sum(positive * negative for positive, negative in zip(positives, negatives))
    return Fraction(2 * wins + ties, 2 * sum(positives) * sum(negatives))


def main():
    rows = []
    for risk in (0, 1):
        for access in (0, 1):
            complication_percent = 10 + 40 * risk
            admission_percent = 10 + 10 * risk + 60 * access
            for admission in (0, 1):
                admission_count = admission_percent if admission else 100 - admission_percent
                for complication in (0, 1):
                    complication_count = complication_percent if complication else 100 - complication_percent
                    count = admission_count * complication_count // 100
                    rows.append((risk, access, admission, complication, count))

    assert sum(row[4] for row in rows) == 400
    baseline_admission = auc(rows, 0, 2)
    access_admission = auc(rows, 1, 2)
    baseline_complication = auc(rows, 0, 3)
    access_complication = auc(rows, 1, 3)
    assert access_admission - baseline_admission == Fraction(25, 99)
    assert baseline_complication - access_complication == Fraction(5, 21)
    assert access_complication == Fraction(1, 2)

    print('Exact synthetic cohort: 400 patients, 100 per risk and access stratum')
    print('Outcome                  Risk baseline    Access-only score')
    print(f'Hospital admission       {float(baseline_admission):.6f}         {float(access_admission):.6f}')
    print(f'Severe complication      {float(baseline_complication):.6f}         {float(access_complication):.6f}')
    print(f'Admission AUROC gain: {float(access_admission - baseline_admission):+.6f}')
    print(f'Complication AUROC change: {float(access_complication - baseline_complication):+.6f}')


if __name__ == '__main__':
    main()
