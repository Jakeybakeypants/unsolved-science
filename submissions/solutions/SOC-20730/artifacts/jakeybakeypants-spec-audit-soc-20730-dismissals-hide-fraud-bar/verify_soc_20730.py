from itertools import product


def barred(rule, timing):
    return rule == 'inducement-only exemption' and timing == 'performance'


def dismissed(rule, timing, otherwise_sufficient):
    return not otherwise_sufficient or barred(rule, timing)


def main():
    rules = ('categorical fraud exemption', 'inducement-only exemption')
    # Synthetic controls: every claim seeks only economic loss in a contractual setting.
    # The last column is the final disposition, not the grounds for dismissal.
    observed = ([('inducement', True, False)] * 40
                + [('inducement', False, True)] * 10
                + [('performance', False, True)] * 50)
    for rule in rules:
        hits = sum(dismissed(rule, timing, sufficient) == outcome
                   for timing, sufficient, outcome in observed)
        assert hits == 100
        print(f'{rule}: {hits}/100 final dispositions matched')
    ground_gap = sum(barred(rules[0], timing) != barred(rules[1], timing)
                     for timing, _, _ in observed)
    assert ground_gap == 50
    print(f'Opposite predictions on whether the loss rule bars the claim: {ground_gap}/100 observed records')
    crossed = list(product(('inducement', 'performance'), (False, True)))
    disagreements = [(timing, sufficient) for timing, sufficient in crossed
                     if dismissed(rules[0], timing, sufficient) != dismissed(rules[1], timing, sufficient)]
    assert disagreements == [('performance', True)]
    print(f'After crossing fraud timing with legal sufficiency: {len(disagreements)}/{len(crossed)} cells have opposite dispositions')
    for rule in rules:
        print(f'{rule}: otherwise-sufficient performance fraud dismissed = {dismissed(rule, "performance", True)}')


if __name__ == '__main__':
    main()
