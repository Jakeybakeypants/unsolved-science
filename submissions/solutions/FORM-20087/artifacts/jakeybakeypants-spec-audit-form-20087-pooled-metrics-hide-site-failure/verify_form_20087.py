from fractions import Fraction


def score(total, predictor):
    site_sizes = (total - 10, 10)
    pooled = [0, 0, 0, 0]
    site_accuracy = []
    for site, size in enumerate(site_sizes):
        correct = 0
        for label in (0, 1):
            for row in range(size // 2):
                features = (
                    label ^ int(site == 0 and row < 5),
                    label ^ int(site == 1),
                )
                prediction = features[predictor]
                pooled[2 * label + prediction] += 1
                correct += int(prediction == label)
        site_accuracy.append(Fraction(correct, size))
    return tuple(pooled), Fraction(pooled[0] + pooled[3], total), tuple(site_accuracy)


def main():
    threshold = Fraction(49, 50)
    print('Illustrative exact threshold:', threshold)
    for total in (1000, 10000):
        a = score(total, 0)
        b = score(total, 1)
        assert a[0] == b[0] == (total // 2 - 5, 5, 5, total // 2 - 5)
        assert a[1] == b[1] == Fraction(total - 10, total)
        assert a[1] >= threshold and b[1] >= threshold
        assert min(a[2]) == Fraction(total - 20, total - 10) >= threshold
        assert min(b[2]) == 0 < threshold
        print(f'N={total}; identical pooled (TN, FP, FN, TP)={a[0]}')
        for name, (_, pooled, sites) in (('A', a), ('B', b)):
            worst = min(sites)
            print(f'{name}: pooled={pooled}; site accuracies={sites[0]}, {sites[1]}; worst={worst}; pooled pass={pooled >= threshold}; worst-site pass={worst >= threshold}')


if __name__ == '__main__':
    main()
