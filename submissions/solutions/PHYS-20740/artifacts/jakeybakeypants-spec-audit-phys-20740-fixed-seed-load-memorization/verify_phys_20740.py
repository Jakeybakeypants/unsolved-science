from random import Random

N = 256
TRIALS = 200

def loads(rng):
    return [rng.choice((1, 3)) for _ in range(N)]

def loss(capacities, incoming):
    total = 0
    for capacity, load in zip(capacities, incoming, strict=True):
        captured = min(capacity, load)
        discharged = load - captured
        unused = capacity - captured
        assert captured + discharged == load
        assert captured + unused == capacity
        total += discharged ** 2 + unused ** 2
    return total / N

# Treatment capacity must be chosen before each incoming load is observed.
# A public fixed seed lets a candidate reconstruct the scored loads in advance.
public_loads = loads(Random(20740))
baseline = [2] * N
replay_policy = list(public_loads)
public_base = loss(baseline, public_loads)
public_replay = loss(replay_policy, public_loads)

# Freeze both policies, then score fresh loads at the same episode indices.
fresh_rng = Random(78123)
fresh_cases = [loads(fresh_rng) for _ in range(TRIALS)]
fresh_base = sum(loss(baseline, case) for case in fresh_cases) / TRIALS
fresh_replay = sum(loss(replay_policy, case) for case in fresh_cases) / TRIALS

print(f'Public fixed-seed loss: baseline={public_base:.6f}, replay={public_replay:.6f}')
print(f'Fresh-draw loss over {N * TRIALS} episodes: baseline={fresh_base:.6f}, replay={fresh_replay:.6f}')
print(f'Public improvement: {100 * (1 - public_replay / public_base):.1f}%')
print(f'Fresh-draw loss ratio, replay / baseline: {fresh_replay / fresh_base:.6f}')
assert public_base == fresh_base == 1.0
assert public_replay == 0.0
assert 1.9 < fresh_replay < 2.1
