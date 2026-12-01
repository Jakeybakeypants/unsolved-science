from itertools import product


def main():
    # Each four-bit table is a proposition over two Boolean inputs.
    # Relative to an oracle axiom supplying a proof of every proposition,
    # applying the axiom to any target yields a well-typed proof term.
    assignments = tuple(product((0, 1), repeat=2))
    tables = tuple(product((0, 1), repeat=len(assignments)))
    certificates = tuple((table, ('oracle', table)) for table in tables)
    relative_accepts = [
        target for target, (reference, argument) in certificates
        if reference == 'oracle' and argument == target
    ]
    false_accepts = [table for table in relative_accepts if not all(table)]
    counterexamples = sum(table.count(0) for table in false_accepts)
    assert (len(relative_accepts), len(false_accepts), counterexamples) == (16, 15, 32)
    print('Oracle-relative certificate check: 16/16 accepted.')
    print('Exact semantic check: 15/16 accepted universal claims are false, with 32 counterexample rows in total.')
    print('Lean 4 witness follows. This script does not run Lean or a repository verifier.')
    print('axiom auditOracle (P : Prop) : P')
    print('theorem auditAnyTarget (P : Prop) : P := auditOracle P')
    print('theorem auditFalse : False := auditAnyTarget False')
    print('#print axioms auditFalse')
    print('Expected Lean dependency for auditFalse: auditOracle. A fresh Lean environment can type-check the witness, but an axiom-policy check must reject it.')


if __name__ == '__main__':
    main()
