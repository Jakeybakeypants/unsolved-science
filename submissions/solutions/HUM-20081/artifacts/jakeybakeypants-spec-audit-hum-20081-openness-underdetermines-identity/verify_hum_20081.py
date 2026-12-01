from itertools import product


def main():
    # World zero is actual. The other eight are counterfactual.
    # Each tuple gives the truth of one proposition across the nine worlds.
    natural = (True,) + (False,) * 8
    moral_candidates = [(True,) + tail for tail in product((False, True), repeat=8)]

    # An inquirer who knows the actual natural fact can entertain either
    # answer to the moral question. A live hypothesis can be false, so
    # the inquirer's hypotheses are separate from the model's worlds.
    live_hypotheses = ((True, False), (True, True))
    open_answers = tuple(sorted({m for n, m in live_hypotheses if n}))

    # The proxy records actual agreement and both live moral answers.
    signatures = {(moral[0] == natural[0], open_answers) for moral in moral_candidates}
    # Equality here is equality of propositions in this finite semantics.
    identity_counts = {False: 0, True: 0}
    for moral in moral_candidates:
        identity_counts[moral == natural] += 1

    screening_passes = sum(
        moral[0] == natural[0] and len(open_answers) == 2
        for moral in moral_candidates
    )
    assert signatures == {(True, (False, True))}
    assert screening_passes == 256
    assert identity_counts == {False: 255, True: 1}
    print(f'Distinct screening signatures: {len(signatures)}')
    print(f'Models passing the openness proxy: {screening_passes}')
    print(f'Passing models with proposition identity: {identity_counts[True]}')
    print(f'Passing models without proposition identity: {identity_counts[False]}')
    print('An always-distinct classifier scores 255/256 on this enumeration and fails on the identity case with the same signature.')


if __name__ == '__main__':
    main()
