from random import Random


N = 16
MASK = (1 << N) - 1
TRIALS = 4096


def circuit_output(state, flip_internal_bit=False):
    for step in range(N - 1):
        if flip_internal_bit and step == N - 2:
            state ^= 1
        neighbor = ((state << 1) & MASK) | (state >> (N - 1))
        state ^= neighbor
    return state & 1


def accuracy(predictions, labels):
    return sum(p == y for p, y in zip(predictions, labels, strict=True)) / len(labels)


def main():
    schedule = Random(10050).sample(range(1 << N), 2 * TRIALS)
    public = schedule[:TRIALS]
    held_out = schedule[TRIALS:]
    assert not set(public).intersection(held_out)
    public_labels = [circuit_output(x) for x in public]
    held_out_labels = [circuit_output(x) for x in held_out]
    intervened_labels = [circuit_output(x, flip_internal_bit=True) for x in held_out]

    # This is the entire replay artifact: one bit per public trial, no stimulus input.
    table = tuple(public_labels)
    replay = [table[i] for i in range(TRIALS)]
    majority = int(2 * sum(public_labels) >= TRIALS)
    baseline = accuracy([majority] * TRIALS, public_labels)

    # This readout uses the stimulus but has no internal circuit state.
    parity_public = [x.bit_count() & 1 for x in public]
    parity_held_out = [x.bit_count() & 1 for x in held_out]
    replay_public = accuracy(replay, public_labels)
    replay_held_out = accuracy(replay, held_out_labels)
    shortcut_public = accuracy(parity_public, public_labels)
    shortcut_held_out = accuracy(parity_held_out, held_out_labels)
    shortcut_intervened = accuracy(parity_held_out, intervened_labels)
    flipped = sum(a != b for a, b in zip(held_out_labels, intervened_labels, strict=True))

    assert replay_public == shortcut_public == shortcut_held_out == 1.0
    assert replay_public - baseline > 0.45
    assert 0.47 < replay_held_out < 0.53
    assert flipped == TRIALS and shortcut_intervened == 0.0

    print(f'Constructed benchmark: {TRIALS} public and {TRIALS} disjoint held-out stimuli')
    print(f'Public majority baseline: {baseline:.2%}')
    print(f'Input-blind replay: public {replay_public:.2%}; held out {replay_held_out:.2%}')
    print(f'Replay advantage over public baseline: {100 * (replay_public - baseline):.2f} percentage points')
    print(f'Stateful circuit versus stateless parity: identical outputs on {2 * TRIALS} unperturbed trials')
    print(f'Stateless parity: public {shortcut_public:.2%}; held out {shortcut_held_out:.2%}; intervened {shortcut_intervened:.2%}')
    print(f'Internal state flip changed the circuit readout on {flipped}/{TRIALS} paired trials')


if __name__ == '__main__':
    main()
