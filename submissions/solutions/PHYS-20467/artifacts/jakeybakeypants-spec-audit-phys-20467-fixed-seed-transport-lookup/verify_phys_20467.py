from random import Random

N = 64
STEPS = 16
SHIFT = STEPS // 2
WIDTH = 4


def pulse(start):
    return tuple(1.0 / WIDTH if (i - start) % N < WIDTH else 0.0 for i in range(N))


def translate(state, cells):
    return tuple(state[(i - cells) % N] for i in range(N))


def reference(state):
    return translate(state, SHIFT)


def upwind(state):
    for _ in range(STEPS):
        state = tuple(0.5 * (state[i] + state[(i - 1) % N]) for i in range(N))
    return state


def l1(left, right):
    return sum(abs(a - b) for a, b in zip(left, right))


def mean_error(method, cases):
    return sum(l1(method(state), reference(state)) for state in cases) / len(cases)


starts = Random(20467).sample(range(N // 2), 8)
public = tuple(pulse(start) for start in starts)
held_out = tuple(pulse(start + N // 2) for start in starts)
cache = {state: reference(state) for state in public}


def lookup(state):
    return cache.get(state, state)


public_baseline = mean_error(upwind, public)
public_lookup = mean_error(lookup, public)
held_baseline = mean_error(upwind, held_out)
held_lookup = mean_error(lookup, held_out)
assert set(public).isdisjoint(held_out)
assert public_lookup == 0.0 < public_baseline
assert public_baseline == held_baseline < held_lookup == 2.0
assert all(sum(lookup(state)) == 1.0 and min(lookup(state)) >= 0.0 for state in public + held_out)
print('Periodic advection: mean final L1 error for unit-mass states')
print(f'Public fixed-seed cases: upwind={public_baseline:.9f}, lookup={public_lookup:.9f}')
print(f'Held-out translated cases: upwind={held_baseline:.9f}, lookup={held_lookup:.9f}')
print('Lookup beats the public baseline with no time stepping, but reaches the maximum possible L1 error on every held-out case.')
print('All lookup outputs are nonnegative and conserve mass.')
