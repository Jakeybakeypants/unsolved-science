from itertools import product

METHODS = ('enable', 'read')


def trace(history, retain_update):
    enabled = False
    outputs = []
    for method in history:
        if method == 'enable':
            enabled = enabled or retain_update
            outputs.append(None)
        elif method == 'read':
            outputs.append(enabled)
        else:
            raise ValueError(method)
    return tuple(outputs)


def agrees(history):
    return trace(history, True) == trace(history, False)


def main():
    # Exhaust the complete no-argument, fresh-instance method interface.
    isolated = sum(agrees((method,)) for method in METHODS)
    assert isolated == len(METHODS)
    print(f'Fresh-instance return agreement: {isolated}/{len(METHODS)} methods')

    assert agrees(())
    pairs = list(product(METHODS, repeat=2))
    witnesses = [history for history in pairs if not agrees(history)]
    assert witnesses == [('enable', 'read')]
    witness = witnesses[0]
    print(f'Shortest distinguishing history: {witness}')
    print(f'Reference returns {trace(witness, True)}; replacement returns {trace(witness, False)}')

    length = 6
    total = len(METHODS) ** length
    mismatches = sum(not agrees(history) for history in product(METHODS, repeat=length))
    assert mismatches == total - (length + 1) == 57
    print(f'Exact length-{length} enumeration: {mismatches}/{total} histories distinguish the objects')
    print('Universal fresh-call agreement: true. Universal same-instance trace agreement: false.')


if __name__ == '__main__':
    main()
