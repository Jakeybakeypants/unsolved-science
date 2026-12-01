from itertools import product


def satisfies(formula, assignment):
    return all(any(assignment[abs(lit) - 1] == (lit > 0) for lit in clause)
               for clause in formula)


def exact_model_count(formula, n):
    return sum(satisfies(formula, row) for row in product((False, True), repeat=n))


def bounded_solver(formula, n, cutoff=3):
    active = min(n, cutoff)
    suffix = (False,) * (n - active)
    return any(satisfies(formula, row + suffix)
               for row in product((False, True), repeat=active))


def main():
    clauses = tuple(tuple(sign * index for index, sign in enumerate(signs, 1))
                    for signs in product((-1, 1), repeat=3))
    checked = 0
    unsat = 0
    for mask in range(1 << len(clauses)):
        formula = tuple(clause for i, clause in enumerate(clauses) if mask & (1 << i))
        count = exact_model_count(formula, 3)
        assert bounded_solver(formula, 3) == (count > 0)
        checked += 1
        unsat += count == 0

    witness = tuple((a, 2 * b, 4) for a, b in product((-1, 1), repeat=2)) + ((1, 2, 3),)
    count = exact_model_count(witness, 4)
    reported = bounded_solver(witness, 4)
    assert (checked, unsat, count, reported) == (256, 1, 7, False)
    print(f'Exact bounded check: {checked}/{checked} correct, including {unsat} UNSAT case')
    print(f'Four-variable witness: {witness}')
    print(f'Exact witness model count: {count}; bounded solver reports SAT: {reported}')


if __name__ == '__main__':
    main()
