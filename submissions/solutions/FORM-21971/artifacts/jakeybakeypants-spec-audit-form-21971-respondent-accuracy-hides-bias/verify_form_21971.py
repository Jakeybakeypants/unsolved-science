from fractions import Fraction

N = 1000
RESPONDENTS = 200
TRAIN_SIZE = 100


def population(missing_positives):
    rows = []
    for i in range(N):
        responded = i < RESPONDENTS
        if responded:
            label = int(i % 5 == 0)
            text = 'approve' if label else 'oppose'
        else:
            label = int(i - RESPONDENTS < missing_positives)
            text = None
        rows.append((i, responded, text, label))
    return rows


def observable(rows):
    return tuple((i, responded, text, label if responded else None)
                 for i, responded, text, label in rows)


def benchmark(view):
    labeled = [(text, label) for _, responded, text, label in view if responded]
    train = labeled[:TRAIN_SIZE]
    test = labeled[TRAIN_SIZE:]
    majority = int(2 * sum(label for _, label in train) > len(train))
    dictionary = dict(train)
    assert all(dictionary[text] == label for text, label in train)
    baseline = [majority for _ in test]
    candidate = [dictionary[text] for text, _ in test]

    def accuracy(predictions):
        return Fraction(sum(pred == label for pred, (_, label) in zip(predictions, test)), len(test))

    def prevalence(predictions):
        return Fraction(sum(predictions), len(predictions))

    return accuracy(baseline), accuracy(candidate), prevalence(baseline), prevalence(candidate)


def truth(rows):
    return Fraction(sum(label for _, _, _, label in rows), len(rows))


def main():
    low = population(0)
    high = population(N - RESPONDENTS)
    assert observable(low) == observable(high)
    baseline_acc, candidate_acc, baseline_est, candidate_est = benchmark(observable(low))
    assert (baseline_acc, candidate_acc) == (Fraction(4, 5), Fraction(1))
    print('Identical observable records in both worlds, including every response flag and labeled response.')
    print(f'Held-out respondent accuracy: baseline={baseline_acc:.2%}, candidate={candidate_acc:.2%}')
    print(f'Prevalence from predicted labels: baseline={baseline_est:.2%}, candidate={candidate_est:.2%}')
    errors = []
    for name, rows in [('A', low), ('B', high)]:
        target = truth(rows)
        base_error = abs(baseline_est - target)
        cand_error = abs(candidate_est - target)
        errors.append((base_error, cand_error))
        print(f'World {name}: true prevalence={target:.2%}; absolute errors in percentage points: baseline={100 * base_error}, candidate={100 * cand_error}')
    assert errors == [(Fraction(4, 100), Fraction(16, 100)), (Fraction(84, 100), Fraction(64, 100))]
    assert errors[0][0] < errors[0][1] and errors[1][0] > errors[1][1]
    bound = (truth(high) - truth(low)) / 2
    assert bound == Fraction(2, 5)
    print(f'Any common point estimate has at least {100 * bound} percentage points of absolute error in one of the two worlds.')
    print('The respondent accuracy gain cannot establish population prevalence improvement.')


if __name__ == '__main__':
    main()
