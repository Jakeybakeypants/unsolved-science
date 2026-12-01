from itertools import product


def main():
    # D and P are descriptive claims. N is a normative conclusion.
    valuations = list(product((False, True), repeat=3))
    descriptive_models = [(d, p, n) for d, p, n in valuations if d and p]

    # A candidate adds the bridge (D and P) implies N as a premise.
    bridge_models = [
        (d, p, n) for d, p, n in valuations if not (d and p) or n
    ]
    screened_models = [row for row in descriptive_models if row in bridge_models]
    before = sum(not n for _, _, n in descriptive_models)
    after = sum(not n for _, _, n in screened_models)

    # Compare the admissible descriptive assignments before and after adding the bridge.
    descriptive_projection = {(d, p) for d, p, _ in valuations}
    bridge_projection = {(d, p) for d, p, _ in bridge_models}
    assert descriptive_projection == bridge_projection
    assert len(descriptive_models) == 2 and before == 1
    assert len(screened_models) == 1 and after == 0

    print(f'Descriptive assignments admitted: {len(descriptive_projection)} of 4 before and after the bridge')
    print(f'Descriptive premises alone: {before} countermodel out of {len(descriptive_models)} compatible valuations')
    print(f'Descriptive premises plus bridge: {after} countermodels out of {len(screened_models)} compatible valuations')
    print('The bridge deletes the N-false valuation without ruling out any descriptive assignment.')


if __name__ == '__main__':
    main()
