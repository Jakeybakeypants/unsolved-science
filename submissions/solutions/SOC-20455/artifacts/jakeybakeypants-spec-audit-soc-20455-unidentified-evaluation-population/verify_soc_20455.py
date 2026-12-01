from fractions import Fraction


def main():
    # Synthetic binary outcomes for correct defensive alert triage.
    screening = (1,) * 1000
    reviewed = (1,) * 100
    omitted = 100
    visible = screening + reviewed
    lower = Fraction(sum(visible), len(visible) + omitted)
    upper = Fraction(sum(visible) + omitted, len(visible) + omitted)
    threshold = Fraction(95, 100)
    assert lower == Fraction(11, 12)
    assert upper == 1
    assert lower < threshold <= upper
    print(f'Stage 1 correct: {sum(screening)}/{len(screening)}')
    print(f'Stage 2 correct: {sum(reviewed)}/{len(reviewed)}')
    print(f'Cases in the illustrative target population absent from both stages: {omitted}')
    print(f'Identical visible evidence permits target accuracy from {lower:.2%} to {upper:.2%}')
    print(f'At an illustrative {threshold:.0%} threshold, opposite conclusions fit the same evidence')


if __name__ == '__main__':
    main()
