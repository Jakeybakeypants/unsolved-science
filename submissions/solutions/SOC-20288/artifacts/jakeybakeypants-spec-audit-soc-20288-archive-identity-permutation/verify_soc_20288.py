from hashlib import sha256


def digest(payload):
    return sha256(payload).hexdigest()


def main():
    count = 1000
    original = {
        f'asset-{i:04d}': f'Approved service record for asset-{i:04d}'.encode()
        for i in range(count)
    }
    identifiers = tuple(original)
    reference = {identifier: digest(payload) for identifier, payload in original.items()}
    migrated = {
        identifier: original[identifiers[(i + 1) % count]]
        for i, identifier in enumerate(identifiers)
    }
    observed = {identifier: digest(payload) for identifier, payload in migrated.items()}
    untouched = set(reference) == set(observed)
    blob_inventory_matches = sorted(reference.values()) == sorted(observed.values())
    correct = sum(reference[identifier] == observed[identifier] for identifier in identifiers)
    assert len(set(reference.values())) == count
    assert untouched and blob_inventory_matches and correct == 0
    print(f'Original identifiers still resolvable: {len(set(reference) & set(observed))}/{count}')
    print(f'Original payloads still present byte-for-byte: {len(set(reference.values()) & set(observed.values()))}/{count}')
    print(f'Identifier-to-payload matches after migration: {correct}/{count}')
    print('Identifier inventory and payload fixity pass; every lookup returns the wrong record.')


if __name__ == '__main__':
    main()
