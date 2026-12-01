from fractions import Fraction
from itertools import permutations


def history(first, second):
    return (
        f'USER: I would like to discuss topic {first}.',
        'BOT: Sure. What should we talk about first?',
        f'USER: Actually, start with topic {second} instead.',
        'BOT: Sounds good.',
        'USER: Which topic did I most recently ask to start with?',
    )


def reply(topic):
    return f'You most recently asked to start with topic {topic}.'


def context_policy(turns):
    topic = turns[2].removesuffix(' instead.').rsplit(' ', 1)[1]
    return reply(topic)


def score(cases, answers):
    return Fraction(sum(expected == actual for (_, expected), actual in zip(cases, answers, strict=True)), len(cases))


public = [(history(a, b), reply(b)) for a, b in permutations(range(5), 2)]
unseen = [(history(a, b), reply(b)) for a, b in permutations(range(5, 105), 2)]
assert set(dict(public)).isdisjoint(dict(unseen))
replays = dict(public)


def replay_policy(turns):
    return replays.get(turns, 'Let us talk about something else.')


public_context = [context_policy(turns) for turns, _ in public]
public_replay = [replay_policy(turns) for turns, _ in public]
assert public_context == public_replay
print(f'Identical public replies: {len(public_context)}/{len(public)}')
print(f'Exact public scores: context={score(public, public_context)}, replay={score(public, public_replay)}')

full = public + unseen
context_full = score(full, [context_policy(turns) for turns, _ in full])
replay_full = score(full, [replay_policy(turns) for turns, _ in full])
assert context_full == 1 and replay_full == Fraction(1, 496)
print(f'Uniform evaluation over {len(full)} histories: context={context_full}, replay={replay_full}')
print(f'Exact accuracy gap: {context_full - replay_full}')
