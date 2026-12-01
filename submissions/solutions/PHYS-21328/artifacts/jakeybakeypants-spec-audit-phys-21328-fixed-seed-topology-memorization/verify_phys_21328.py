from random import Random

# Model of a benchmark permitted by the published criterion, not the pending adapter.
TOPS = ((0, 1, 2, 3), (0, 2, 1, 3), (0, 3, 1, 2))
SITES = 48

def cases(seed, count):
    rng = Random(seed)
    for _ in range(count):
        label = rng.randrange(3)
        a, b, c, d = TOPS[label]
        alignment = bytearray()
        site = [0] * 4
        for _ in range(SITES):
            left = rng.getrandbits(1)
            right = left ^ (rng.random() < 0.25)
            site[a] = left ^ (rng.random() < 0.20)
            site[b] = left ^ (rng.random() < 0.20)
            site[c] = right ^ (rng.random() < 0.20)
            site[d] = right ^ (rng.random() < 0.20)
            alignment.extend(site)
        yield bytes(alignment), label

def infer(alignment):
    votes = [0, 0, 0]
    for i in range(0, len(alignment), 4):
        site = alignment[i:i + 4]
        for k, (a, b, c, d) in enumerate(TOPS):
            votes[k] += site[a] == site[b] and site[c] == site[d] and site[a] != site[c]
    return max(range(3), key=votes.__getitem__)

def accuracy(predict, data):
    return sum(predict(x) == y for x, y in data) / len(data)

def main():
    public = list(cases(21328, 2048))
    table = dict(cases(21328, 2048))
    fresh = list(cases(21329, 4096))

    def memorize(alignment):
        return table.get(alignment, 0)

    overlap = sum(x in table for x, _ in fresh)
    public_lookup = accuracy(memorize, public)
    public_infer = accuracy(infer, public)
    fresh_lookup = accuracy(memorize, fresh)
    fresh_infer = accuracy(infer, fresh)
    fresh_constant = accuracy(lambda x: 0, fresh)
    print(f'Public seed: lookup={public_lookup:.4%}, split-vote baseline={public_infer:.4%}, lookup advantage={100 * (public_lookup - public_infer):.2f} percentage points')
    print(f'Fresh seed: lookup={fresh_lookup:.4%}, split-vote baseline={fresh_infer:.4%}, constant={fresh_constant:.4%}')
    print(f'Fresh alignments found in public table: {overlap}/{len(fresh)}')
    assert len(table) == len(public)
    assert public_lookup == 1 and public_lookup - public_infer > 0.02
    assert overlap == 0 and fresh_lookup == fresh_constant
    assert abs(fresh_lookup - 1 / 3) < 0.04
    assert fresh_infer - fresh_lookup > 0.25

if __name__ == '__main__':
    main()
