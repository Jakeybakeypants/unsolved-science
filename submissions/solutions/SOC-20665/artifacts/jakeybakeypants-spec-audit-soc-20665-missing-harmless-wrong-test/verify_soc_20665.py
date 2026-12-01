from itertools import product


def harm_required(wrongful, harmful, gate):
    return wrongful & harmful & gate


def harm_not_required(wrongful, harmful, gate):
    return wrongful & gate


def main():
    # harm means harm to others; gate represents shared background safeguards.
    # These are stipulated analytical cases, not legal or moral ground truth.
    cases = list(product((0, 1), repeat=3))
    diagnostic = (1, 0, 1)
    screened = [case for case in cases if case != diagnostic]
    rules = (harm_required, harm_not_required)
    scores = [sum(rule(*case) == harm_required(*case) for case in screened) for rule in rules]
    disagreements = [case for case in cases if harm_required(*case) != harm_not_required(*case)]
    gate_passes = sum(case[2] for case in cases)
    assert scores == [7, 7]
    assert disagreements == [diagnostic]
    assert all(not rule(*case) for rule in rules for case in cases if not case[0] or not case[2])
    print(f'Screen against synthetic reference: {scores[0]}/{len(screened)} vs {scores[1]}/{len(screened)} exact matches')
    print(f'Among gate-passing cases: {len(disagreements)}/{gate_passes} predictions differ')
    print(f'For a stipulated harmless wrong that passes the gate: eligibility = {harm_required(*diagnostic)} vs {harm_not_required(*diagnostic)}')


if __name__ == '__main__':
    main()
