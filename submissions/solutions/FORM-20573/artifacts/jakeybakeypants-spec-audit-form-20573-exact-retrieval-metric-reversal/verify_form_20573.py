from fractions import Fraction


def score(ranking, relevant):
    hits = 0
    precision_sum = Fraction(0)
    for rank, item in enumerate(ranking, start=1):
        if item in relevant:
            hits += 1
            precision_sum += Fraction(hits, rank)
    assert hits == len(relevant)
    return Fraction(int(ranking[0] in relevant)), precision_sum / len(relevant)


def main():
    positive = list(range(100))
    negative = list(range(100, 10100))
    relevant = frozenset(positive)
    corpus = set(positive + negative)
    rankings = {
        'A': positive[:1] + negative + positive[1:],
        'B': negative[:1] + positive + negative[1:],
    }
    threshold = Fraction(9, 10)
    results = {}
    print('Fixed query labels: 100 relevant and 10000 nonrelevant items.')
    print('One tie-free ranking per method; only the acceptance metric changes.')
    for name, ranking in rankings.items():
        assert len(ranking) == len(corpus) and set(ranking) == corpus
        p1, ap = score(ranking, relevant)
        results[name] = (p1, ap)
        print(f'{name}: P@1={p1}, AP={float(ap):.8f}; at 9/10, P@1 pass={p1 >= threshold}, AP pass={ap >= threshold}')
    a1, aa = results['A']
    b1, ba = results['B']
    assert aa == (1 + sum(Fraction(k, 10000 + k) for k in range(2, 101))) / 100
    assert ba == sum(Fraction(k, k + 1) for k in range(1, 101)) / 100
    assert a1 >= threshold > b1
    assert ba >= threshold > aa
    assert aa < Fraction(16, 1000) and ba > Fraction(95, 100)
    print('Exact rational checks: P@1 accepts only A; AP accepts only B.')
    print('A has perfect P@1 but AP below 0.016; B has zero P@1 but AP above 0.95.')


if __name__ == '__main__':
    main()
