from fractions import Fraction


def recall_scores(rankings, judgments, cutoff):
    hits = []
    totals = []
    for ranking, relevant in zip(rankings, judgments, strict=True):
        assert len(ranking) == len(set(ranking)) == 20
        assert set(ranking) == set(range(20))
        assert relevant and relevant <= set(ranking)
        hits.append(len(set(ranking[:cutoff]) & relevant))
        totals.append(len(relevant))
    macro = sum(Fraction(h, n) for h, n in zip(hits, totals, strict=True)) / len(totals)
    micro = Fraction(sum(hits), sum(totals))
    return tuple(hits), macro, micro


def main():
    natural = list(range(20))
    shifted = natural[10:] + natural[:10]
    judgments = [{0}, set(range(10))]
    a = recall_scores([natural, shifted], judgments, 10)
    b = recall_scores([shifted, list(range(8)) + [10, 11, 8, 9] + list(range(12, 20))], judgments, 10)
    assert a == ((1, 0), Fraction(1, 2), Fraction(1, 11))
    assert b == ((0, 8), Fraction(2, 5), Fraction(8, 11))
    threshold = Fraction(9, 20)
    assert a[1] >= threshold > b[1]
    assert b[2] >= threshold > a[2]
    print('Synthetic specification witness: fixed judgments, rankings, cutoff and threshold')
    print(f'Relevant documents per query: {[len(r) for r in judgments]}; cutoff=10; threshold={threshold}')
    for label, (hits, macro, micro) in [('A', a), ('B', b)]:
        print(f'{label}: hits={hits}, macro recall={macro}, micro recall={micro}')
    print('Macro threshold accepts A only; micro threshold accepts B only.')
    print(f'Exact A-minus-B margins: macro={a[1] - b[1]}, micro={a[2] - b[2]}')


if __name__ == '__main__':
    main()
