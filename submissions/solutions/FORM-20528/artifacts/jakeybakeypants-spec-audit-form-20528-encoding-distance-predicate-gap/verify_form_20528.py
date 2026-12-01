from itertools import combinations, product


def encode(message, generator):
    return tuple(
        sum(bit * coefficient for bit, coefficient in zip(message, column)) % 2
        for column in zip(*generator)
    )


def audit(label, generator):
    messages = tuple(product((0, 1), repeat=2))
    codewords = tuple(encode(message, generator) for message in messages)
    distance = min(sum(a != b for a, b in zip(x, y)) for x, y in combinations(codewords, 2))
    errors = [(0,) * 6] + [tuple(i == j for i in range(6)) for j in range(6)]
    owners = {}
    for message, codeword in zip(messages, codewords):
        for error in errors:
            received = tuple(bit ^ flip for bit, flip in zip(codeword, error))
            owners.setdefault(received, set()).add(message)
    ambiguous = {word: sorted(group) for word, group in owners.items() if len(group) > 1}
    print(f'{label}: distinct encodings={len(set(codewords))}/4, minimum distance={distance}, ambiguous received words={len(ambiguous)}, distinct received words={len(owners)}/28')
    return len(set(codewords)), distance, ambiguous, len(owners)


weak = audit('systematic zero-padded code', ((1, 0, 0, 0, 0, 0), (0, 1, 0, 0, 0, 0)))
strong = audit('two triple-repetition blocks', ((1, 1, 1, 0, 0, 0), (0, 0, 0, 1, 1, 1)))
assert (weak[0], weak[1], len(weak[2]), weak[3]) == (4, 1, 4, 20)
assert (strong[0], strong[1], len(strong[2]), strong[3]) == (4, 3, 0, 28)
witness = (0, 0, 0, 0, 0, 0)
assert weak[2][witness] == [(0, 0), (0, 1), (1, 0)]
print(f'All-zero received word is consistent with {len(weak[2][witness])} weak-code messages under at most one bit error: {weak[2][witness]}')
