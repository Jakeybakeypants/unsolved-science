from itertools import product


def identity_closure(premises):
    return premises


def threshold_closure(premises):
    return 15 if premises.bit_count() >= 3 else premises


def included(left, right):
    return left & right == left


def consequence(closure, premises, conclusion):
    return bool(closure(premises) & (1 << conclusion))


def main():
    premise_sets = range(16)
    for closure in (identity_closure, threshold_closure):
        assert all(included(p, closure(p)) for p in premise_sets)
        assert all(closure(closure(p)) == closure(p) for p in premise_sets)
        assert all(included(closure(p), closure(q))
                   for p, q in product(premise_sets, repeat=2) if included(p, q))

    queries = list(product(premise_sets, range(4)))
    bounded = [(p, c) for p, c in queries if p.bit_count() <= 2]
    disagreements = [(p, c) for p, c in queries
                     if consequence(identity_closure, p, c)
                     != consequence(threshold_closure, p, c)]
    assert len(bounded) == 44
    assert len(queries) == 64
    assert len(disagreements) == 4
    assert all(query not in disagreements for query in bounded)
    assert (7, 3) in disagreements
    print('Both models satisfy extensivity, monotonicity and idempotence.')
    print(f'Exact checks with at most two premises agree on {len(bounded)}/{len(bounded)} queries.')
    print(f'Full-domain comparison disagrees on {len(disagreements)}/{len(queries)} queries.')
    print('With premises {0, 1, 2} and conclusion 3, identity says false and threshold says true.')


if __name__ == '__main__':
    main()
