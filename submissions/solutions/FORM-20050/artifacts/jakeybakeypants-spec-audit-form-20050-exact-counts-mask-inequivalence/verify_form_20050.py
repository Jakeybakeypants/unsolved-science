from collections import defaultdict, deque

BOUND = 20
ALPHABET = '01'
START = (0, '')


def step(state, symbol):
    length, _ = state
    length = min(length + 1, BOUND + 1)
    return length, symbol if length > BOUND else ''


def accepts(state, ending):
    length, last = state
    return length <= BOUND or last == ending


def shortest_disagreement():
    queue = deque([(START, '')])
    seen = {START}
    while queue:
        state, word = queue.popleft()
        if accepts(state, '0') != accepts(state, '1'):
            return word, state
        for symbol in ALPHABET:
            following = step(state, symbol)
            if following not in seen:
                seen.add(following)
                queue.append((following, word + symbol))
    raise AssertionError('Expected a distinguishing word')


def main():
    counts = {START: 1}
    for length in range(129):
        expected = 1 << (length if length <= BOUND else length - 1)
        for ending in ALPHABET:
            assert sum(count for state, count in counts.items()
                       if accepts(state, ending)) == expected
        disagreement = sum(count for state, count in counts.items()
                           if accepts(state, '0') != accepts(state, '1'))
        assert disagreement == (0 if length <= BOUND else 1 << length)
        following = defaultdict(int)
        for state, count in counts.items():
            for symbol in ALPHABET:
                following[step(state, symbol)] += count
        counts = following

    word, state = shortest_disagreement()
    assert word == '0' * (BOUND + 1)
    print('Exact accepted-word counts agree at lengths 0 through 128.')
    print('Counts agree at every length by a bijection: fix short words and flip the final bit of long words.')
    print(f'Shortest disagreement has length {len(word)}: {word}')
    print(f'Regex ending in 0 accepts witness: {accepts(state, "0")}')
    print(f'Regex ending in 1 accepts witness: {accepts(state, "1")}')
    print(f'At length {len(word)}, both counts are {1 << BOUND:,}, yet all {1 << len(word):,} words have opposite membership.')


if __name__ == '__main__':
    main()
