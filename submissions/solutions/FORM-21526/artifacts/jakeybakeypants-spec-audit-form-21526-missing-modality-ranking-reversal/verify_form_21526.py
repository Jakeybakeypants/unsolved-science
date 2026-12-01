from fractions import Fraction


def score(predictions, trials):
    correct = {}
    totals = {}
    for prediction, (speaker, condition) in zip(predictions, trials, strict=True):
        totals[condition] = totals.get(condition, 0) + 1
        correct[condition] = correct.get(condition, 0) + int(prediction == speaker)
    pooled = Fraction(sum(correct.values()), len(trials))
    per_condition = {condition: Fraction(correct[condition], total) for condition, total in totals.items()}
    macro = sum(per_condition.values()) / len(per_condition)
    return pooled, macro, per_condition


def main():
    trials = [(i % 2, 'both streams') for i in range(900)]
    trials += [(i % 2, 'one stream missing') for i in range(100)]
    brittle = [speaker if condition == 'both streams' else 1 - speaker for speaker, condition in trials]
    robust = [speaker if (i < 810 or 900 <= i < 980) else 1 - speaker for i, (speaker, _) in enumerate(trials)]
    a_pool, a_macro, a_rates = score(brittle, trials)
    b_pool, b_macro, b_rates = score(robust, trials)
    assert (a_pool, a_macro, b_pool, b_macro) == (Fraction(9, 10), Fraction(1, 2), Fraction(89, 100), Fraction(17, 20))
    assert a_rates['one stream missing'] == 0
    assert b_rates['one stream missing'] == Fraction(4, 5)
    assert a_pool > b_pool and a_macro < b_macro
    print('Synthetic evaluation with 900 complete and 100 missing-stream trials')
    print(f'Brittle system: pooled={a_pool}, condition macro={a_macro}, missing={a_rates["one stream missing"]}')
    print(f'Robust system: pooled={b_pool}, condition macro={b_macro}, missing={b_rates["one stream missing"]}')
    print('Exact pooled accuracy selects the brittle system. Exact condition-macro accuracy selects the robust system.')


if __name__ == '__main__':
    main()
