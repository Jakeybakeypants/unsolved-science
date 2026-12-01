def main():
    width = 16
    size = 1 << width
    mask = size - 1
    integer_failures = []
    word_failures = []
    for x in range(size):
        integer_next = x + 1
        word_next = (x + 1) & mask
        if integer_next <= x:
            integer_failures.append((x, integer_next))
        if word_next <= x:
            word_failures.append((x, word_next))
    assert integer_failures == []
    assert word_failures == [(65535, 0)]
    print(f'Claim: increment strictly increases x for every input from 0 through {mask}')
    print(f'Exact integer semantics: {size - len(integer_failures)}/{size} pass; universal claim TRUE')
    print(f'Exact unsigned {width}-bit semantics: {size - len(word_failures)}/{size} pass; universal claim FALSE')
    x, successor = word_failures[0]
    print(f'Counterexample: x={x}, integer successor={x + 1}, word successor={successor}')
    print('Both checks exhaust the same input set without approximation; only the arithmetic semantics change.')


if __name__ == '__main__':
    main()
