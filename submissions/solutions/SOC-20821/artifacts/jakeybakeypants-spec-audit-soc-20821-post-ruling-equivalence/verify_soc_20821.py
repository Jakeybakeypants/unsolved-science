from itertools import product


def individual_norm(facts, ruling_issued, constitutive):
    eligible = all(facts)
    return int(eligible and (ruling_issued or not constitutive))


def reviewed_record(facts, constitutive):
    return (*facts, int(all(facts)), individual_norm(facts, True, constitutive))


def main():
    cases = list(product((0, 1), repeat=2))
    declaratory = [reviewed_record(f, False) for f in cases]
    constitutive = [reviewed_record(f, True) for f in cases]
    matches = sum(a == b for a, b in zip(declaratory, constitutive))
    assert declaratory == constitutive
    print(f'Exact matches on exhaustive post-ruling records: {matches}/{len(cases)}')
    print('Records contain both rule predicates, ruling disposition, and post-ruling norm status.')

    disagrees = 0
    for facts in cases:
        deltas = []
        for model in (False, True):
            before = individual_norm(facts, False, model)
            after = individual_norm(facts, True, model)
            deltas.append(after - before)
        disagrees += deltas[0] != deltas[1]
        if all(facts):
            assert deltas == [0, 1]
            print(f'Eligible case, effect of issuing the ruling on individual-norm existence: declaratory={deltas[0]}, constitutive={deltas[1]}')
    assert disagrees == 1
    print(f'Issuance-effect disagreement: {disagrees}/{len(cases)} cases, including every eligible case.')
    print('Any score using only the reviewed records must tie the two models.')


if __name__ == '__main__':
    main()
