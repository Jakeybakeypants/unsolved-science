from hashlib import sha256


def manifest(package):
    return {name: sha256(data).hexdigest() for name, data in package.items()}


def render(package):
    palette = package['palette.rgb']
    if len(palette) != 6:
        raise ValueError('Expected two RGB palette entries')
    if any(index > 1 for index in package['map.idx']):
        raise ValueError('Pixel index outside palette')
    return [palette[3 * index:3 * index + 3] for index in package['map.idx']]


def agreement(reference, candidate):
    assert len(reference) == len(candidate) > 0
    return sum(a == b for a, b in zip(reference, candidate)) / len(reference)


def main():
    indices = bytes((0, 1)) * 5000
    land = bytes((190, 150, 80))
    water = bytes((20, 80, 170))
    source = {'map.idx': indices, 'palette.rgb': land + water}
    reference = render(source)
    expected_index_hash = manifest(source)['map.idx']
    candidates = {
        'faithful': dict(source),
        'palette swapped during migration': {'map.idx': indices, 'palette.rgb': water + land},
    }
    expected_scores = {'faithful': 1.0, 'palette swapped during migration': 0.0}
    for name, candidate in candidates.items():
        recorded = manifest(candidate)
        restored = {path: bytes(bytearray(data)) for path, data in candidate.items()}
        observed = manifest(restored)
        verified = sum(observed.get(path) == digest for path, digest in recorded.items())
        index_match = observed['map.idx'] == expected_index_hash
        rendered = render(restored)
        fidelity = agreement(reference, rendered)
        assert verified == len(recorded) == len(observed) == 2
        assert index_match and len(rendered) == 10000
        assert fidelity == expected_scores[name]
        print(f'{name}: {verified}/{len(recorded)} archived files pass fixity; source index hash matches={index_match}; {len(rendered)} pixels decode; source RGB agreement={fidelity:.0%}')
    print('A repeatable fixity and decode check accepts both packages. Only a source-anchored rendering comparison distinguishes them.')


if __name__ == '__main__':
    main()
