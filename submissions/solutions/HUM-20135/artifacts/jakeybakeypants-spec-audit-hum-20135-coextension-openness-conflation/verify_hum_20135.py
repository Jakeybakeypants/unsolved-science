from itertools import combinations


def summarize(natural, good):
    pairs = tuple(zip(natural, good, strict=True))
    screening = (pairs[0][0] == pairs[0][1], sum(natural), sum(good))
    disagreements = sum(n != g for n, g in pairs)
    counterexample_possible = disagreements > 0
    return screening, disagreements, counterexample_possible


def main():
    # Index zero is the actual world. All four worlds are accessible from it.
    natural = (1, 1, 0, 0)
    outcomes = set()
    for other_true_world in combinations(range(1, 4), 1):
        good = tuple(int(i == 0 or i in other_true_world) for i in range(4))
        screening, disagreements, counterexample_possible = summarize(natural, good)
        assert screening == (True, 2, 2)
        outcomes.add((disagreements, counterexample_possible))
        print(f'good={good}, actual coextension={screening[0]}, true-world counts={screening[1:]}, accessible disagreements={disagreements}/4, possible counterexample={counterexample_possible}')
    assert outcomes == {(0, False), (2, True)}
    print('Three models share the screening result and yield both verdicts on necessity.')


if __name__ == '__main__':
    main()
