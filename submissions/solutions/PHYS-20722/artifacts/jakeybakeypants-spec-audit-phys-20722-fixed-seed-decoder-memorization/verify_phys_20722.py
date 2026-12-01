from math import erfc, sqrt
from random import Random

N = 16384
SIGMA = 0.8
PUBLIC_SEED = 20722
FRESH_SEED = 71903


def channel_data(seed):
    rng = Random(seed)
    data = []
    for _ in range(N):
        bit = rng.getrandbits(1)
        received = (2 * bit - 1) + rng.gauss(0, SIGMA)
        data.append((received, bit))
    return data


def baseline(received):
    return int(received >= 0)


# Offline construction from the public benchmark seed. The scoring call
# supplies only a received sample, not its label or position.
answers = dict(channel_data(PUBLIC_SEED))
assert len(answers) == N


def candidate(received):
    return answers.get(received, baseline(received))


def errors(decoder, data):
    return sum(decoder(received) != bit for received, bit in data)


def report(label, data):
    reference = errors(baseline, data)
    submitted = errors(candidate, data)
    hits = sum(received in answers for received, _ in data)
    print(f'{label}: table hits {hits}/{N}; baseline errors {reference}/{N} '
          f'(BER {reference / N:.6f}); candidate errors {submitted}/{N} '
          f'(BER {submitted / N:.6f})')
    return reference, submitted, hits


public = channel_data(PUBLIC_SEED)
reference, submitted, hits = report('Public fixed seed', public)
assert reference > submitted == 0 and hits == N
assert errors(candidate, channel_data(PUBLIC_SEED)) == 0
reference, submitted, hits = report('Independent seed, same channel', channel_data(FRESH_SEED))
assert reference == submitted and hits == 0
print(f'Bayes-optimal fresh-sample BER: {0.5 * erfc(1 / (sqrt(2) * SIGMA)):.6f}')
print('Strict public baseline win reproduced; no fresh-channel gain.')
