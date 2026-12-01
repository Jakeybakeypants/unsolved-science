from fractions import Fraction


def advance(state, steps):
    previous, current = state
    for _ in range(steps):
        previous, current = current, Fraction(1) / previous
    return previous, current


def main():
    fixed = (Fraction(1), Fraction(1))
    generic = (Fraction(2), Fraction(3))
    assert advance(fixed, 2) == fixed
    assert advance(generic, 2) == (Fraction(1, 2), Fraction(1, 3))
    assert advance(generic, 2) != generic
    assert advance(generic, 4) == generic
    assert all(advance(generic, step) != generic for step in range(1, 4))
    for label, state in [('Fixed-point test', fixed), ('Counterexample', generic)]:
        after_two = advance(state, 2)
        residual = max(abs(actual - initial) for actual, initial in zip(after_two, state))
        print(f'{label}: initial={tuple(map(str, state))}, after 2={tuple(map(str, after_two))}, exact max residual={residual}')
    print('The generic counterexample has least period 4. The fixed-point test accepts the false universal period-2 claim with zero approximation.')


if __name__ == '__main__':
    main()
