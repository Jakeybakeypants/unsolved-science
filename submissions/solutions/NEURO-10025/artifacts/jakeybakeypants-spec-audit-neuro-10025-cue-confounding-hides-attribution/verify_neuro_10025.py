from fractions import Fraction


def report_counts(cue):
    return (95, 5) if cue == 0 else (5, 95)


def external_model(internal, external):
    return report_counts(external)


def internal_model(internal, external):
    return report_counts(internal)


def accuracy(model, trials):
    correct = 0
    total = 0
    for internal, external, counts in trials:
        prediction = model(internal, external)
        predicted_report = int(prediction[1] > prediction[0])
        correct += counts[predicted_report]
        total += sum(counts)
    return Fraction(correct, total)


def main():
    states = [(internal, external) for internal in (0, 1) for external in (0, 1)]
    # The illustrative ground truth makes the external cue drive reports.
    trials = [(i, e, external_model(i, e)) for i, e in states]
    matched = [row for row in trials if row[0] == row[1]]
    crossed = [row for row in trials if row[0] != row[1]]

    for internal, external, observed in matched:
        assert external_model(internal, external) == internal_model(internal, external) == observed

    matched_external = accuracy(external_model, matched)
    matched_internal = accuracy(internal_model, matched)
    crossed_external = accuracy(external_model, crossed)
    crossed_internal = accuracy(internal_model, crossed)
    assert matched_external == matched_internal == Fraction(95, 100)
    assert crossed_external == Fraction(95, 100)
    assert crossed_internal == Fraction(5, 100)

    print('Matched cues: identical report distributions in every tested condition')
    print(f'Matched-cue accuracy: external {float(matched_external):.0%}, internal {float(matched_internal):.0%}')
    print(f'Crossed-cue accuracy: external {float(crossed_external):.0%}, internal {float(crossed_internal):.0%}')
    for internal, external, _ in crossed:
        external_p = Fraction(external_model(internal, external)[1], 100)
        internal_p = Fraction(internal_model(internal, external)[1], 100)
        distance = abs(external_p - internal_p)
        assert distance == Fraction(9, 10)
        print(f'Internal cue {internal}, external cue {external}: P(report=1) is {float(external_p):.0%} for the external model and {float(internal_p):.0%} for the internal model; total variation {float(distance):.2f}')


if __name__ == '__main__':
    main()
