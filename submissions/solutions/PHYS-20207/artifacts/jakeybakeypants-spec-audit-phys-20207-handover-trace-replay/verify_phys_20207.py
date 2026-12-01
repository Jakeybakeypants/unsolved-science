from random import Random

N = 4096


def make_trace(seed):
    rng = Random(seed)
    return tuple(rng.getrandbits(1) for _ in range(N))


def failures(policy, trace):
    return sum(policy(i) != usable_cell for i, usable_cell in enumerate(trace))


# Each trial requires exactly one target commitment before the old link drops.
# Both targets look identical at commitment; a fresh blockage leaves one usable.
public_trace = make_trace(20207)
held_out_trace = make_trace(20208)


def causal_baseline(trial):
    return 0


# Build the table offline from the disclosed scoring trace. At decision time
# the policy reads only the trial index, not measurements or current state.
replay = public_trace.__getitem__
public_baseline = failures(causal_baseline, public_trace)
public_replay = failures(replay, public_trace)
held_out_baseline = failures(causal_baseline, held_out_trace)
held_out_replay = failures(replay, held_out_trace)

# Enumerate both equally likely post-commitment outcomes for each legal action.
# Randomized policies mix these rows, so they also have expected loss 0.5.
conditional_losses = tuple(
    sum(target != usable_cell for usable_cell in (0, 1)) / 2
    for target in (0, 1)
)
assert conditional_losses == (0.5, 0.5)
assert public_replay == 0 < public_baseline
assert 0.45 < held_out_replay / N < 0.55

print(f'Public fixed trace: baseline {public_baseline}/{N} failures '
      f'({public_baseline / N:.2%}); replay {public_replay}/{N} ({public_replay / N:.2%})')
print(f'Independent trace: baseline {held_out_baseline}/{N} failures '
      f'({held_out_baseline / N:.2%}); replay {held_out_replay}/{N} ({held_out_replay / N:.2%})')
print(f'Exact causal expected failure rate under the independent fair-blockage model: '
      f'{min(conditional_losses):.2%}, even with access to all past trials')