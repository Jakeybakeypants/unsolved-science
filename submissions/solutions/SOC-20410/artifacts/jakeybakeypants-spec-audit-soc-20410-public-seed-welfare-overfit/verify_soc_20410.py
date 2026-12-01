from random import Random

N = 8192
PUBLIC_SEED = 20410
FRESH_SEED = 20411


def scenarios(seed):
    rng = Random(seed)
    for _ in range(N):
        public_tag = rng.getrandbits(64)
        cost_a = (1, 8)[rng.getrandbits(1)]
        cost_b = (1, 8)[rng.getrandbits(1)]
        yield public_tag, 6 - cost_a - cost_b


def score(policy, batch):
    return sum(policy(tag) * surplus for tag, surplus in batch) / len(batch)


public = list(scenarios(PUBLIC_SEED))
fresh = list(scenarios(FRESH_SEED))

# Fit once from disclosed benchmark draws, before either scoring call.
fitted = {tag: int(surplus > 0) for tag, surplus in public}
assert len(fitted) == N
assert all(tag not in fitted for tag, _ in fresh)


def candidate(tag):
    return fitted.get(tag, 1)


def baseline(tag):
    return 0


public_gain = score(candidate, public) - score(baseline, public)
fresh_gain = score(candidate, fresh) - score(baseline, fresh)
assert public_gain == sum(max(0, surplus) for _, surplus in public) / N
assert public_gain > 0.8 and fresh_gain < -2.5

surpluses = [6 - a - b for a in (1, 8) for b in (1, 8)]
expected_unseen = sum(surpluses) / len(surpluses)
assert expected_unseen == -3
expected_population = expected_unseen * (1 - sum(fitted.values()) / (2 ** 64))
print(f'Public fixed-seed mean welfare gain over baseline: {public_gain:+.6f}')
print(f'Fresh-seed mean welfare gain over baseline:        {fresh_gain:+.6f}')
print(f'Exact expected gain on unseen tags:               {expected_unseen:+.6f}')
print(f'Exact population gain including tag matches:      {expected_population:+.6f}')
print('The candidate attains the public batch oracle score using only public tags at decision time.')
