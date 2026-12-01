from random import Random


def simulate(seed, n=1000):
    rng = Random(seed)
    labels = [0, 1] * (n // 2)
    rng.shuffle(labels)
    flipped = set(rng.sample(range(n), n // 5))
    return [((seed, i), label ^ int(i in flipped), label)
            for i, label in enumerate(labels)]


def accuracy(rows, predict):
    return sum(predict(case_id, signal) == label
               for case_id, signal, label in rows) / len(rows)


public_seed = 20705
public_rows = simulate(public_seed)
replay_table = {case_id: label for case_id, _, label in public_rows}


def replay(case_id, signal):
    return replay_table.get(case_id, 0)


def baseline(case_id, signal):
    return signal


public = (accuracy(public_rows, replay), accuracy(public_rows, baseline))
print('Synthetic upstream fault classification; not a run of the pending adapter')
print(f'Public seed: replay={public[0]:.1%}, baseline={public[1]:.1%}, margin={(public[0] - public[1]) * 100:+.1f} pp')
assert public == (1.0, 0.8)
assert accuracy(simulate(public_seed), replay) == public[0]

heldout_rows = [row for seed in range(30001, 30009) for row in simulate(seed)]
assert all(case_id not in replay_table for case_id, _, _ in heldout_rows)
heldout = (accuracy(heldout_rows, replay), accuracy(heldout_rows, baseline))
print(f'Held out ({len(heldout_rows)} cases): replay={heldout[0]:.1%}, baseline={heldout[1]:.1%}, margin={(heldout[0] - heldout[1]) * 100:+.1f} pp')
assert heldout == (0.5, 0.8)
