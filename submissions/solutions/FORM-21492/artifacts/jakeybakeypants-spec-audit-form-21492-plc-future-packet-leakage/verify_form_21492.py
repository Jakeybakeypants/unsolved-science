from fractions import Fraction


def squared_error(prediction, target):
    assert len(prediction) == len(target)
    return sum((p - t) ** 2 for p, t in zip(prediction, target))


def mean_loss(predictions, targets):
    assert len(predictions) == len(targets)
    return Fraction(sum(squared_error(p, t) for p, t in zip(predictions, targets)), sum(map(len, targets)))


shape = tuple(range(10)) + tuple(range(10, 0, -1))
wave = tuple(64 * x for x in shape + tuple(-x for x in shape)) * 4
silence = (0,) * len(wave)
targets = (wave, tuple(-x for x in wave))
energy = Fraction(squared_error(silence, wave), len(wave))
assert len(wave) == 160 and energy == 137216

for budget in (0, 1, 4):
    # Packet 1 is erased; the copy arrives one packet beyond the deadline.
    clean = tuple((wave, target) + (silence,) * budget + (target,) for target in targets)
    received = tuple((stream[0], None) + stream[2:] for stream in clean)
    prefixes = tuple(stream[:2 + budget] for stream in received)
    assert prefixes[0] == prefixes[1]
    late_copy = tuple(stream[2 + budget] for stream in received)
    late_loss = mean_loss(late_copy, targets)
    deadline_loss = mean_loss((silence, silence), targets)
    # For any common output y, averaging the errors against w and -w
    # cancels the cross term: average MSE = mean(y squared) + energy.
    # This identity also holds in expectation for a randomized output.
    for output in (silence, wave, targets[1], (17,) * len(wave)):
        assert mean_loss((output, output), targets) == Fraction(squared_error(output, silence), len(wave)) + energy
    assert late_loss == 0 and deadline_loss == energy
    print(f'Lookahead budget: {budget} packets; copied packet arrives at offset {budget + 1}')
    print(f'  Offline copier MSE: {late_loss}; minimum deadline-respecting mean MSE: {deadline_loss} PCM-count squared')
