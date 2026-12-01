from fractions import Fraction as F

# Each row has 100 units: observed disclosure, observed nondisclosure,
# missing with latent disclosure, missing with latent nondisclosure.
# Latent refers to what would be reported if an answer were obtained in
# the assigned mode, not to whether the underlying behavior occurred.
world_a = ((36, 24, 34, 6), (24, 36, 6, 34))
world_b = ((36, 24, 6, 34), (24, 36, 34, 6))


def observed(world):
    return tuple((yes, no, my + mn) for yes, no, my, mn in world)


def full_contrast(world):
    return F(world[0][0] + world[0][2], 100) - F(world[1][0] + world[1][2], 100)


def brier(rows, predictions):
    loss = sum(yes * (1 - p) ** 2 + no * p ** 2
               for (yes, no, missing), p in zip(rows, predictions))
    return loss / sum(yes + no for yes, no, missing in rows)


# Either pair of mode-specific margins defines a valid randomized model:
# take the product joint law of the two potential mode records, then
# assign mode independently with probability one half each.
assert all(sum(row) == 100 for world in (world_a, world_b) for row in world)
rows = observed(world_a)
assert rows == observed(world_b)
mode_rates = tuple(F(yes, yes + no) for yes, no, missing in rows)
pooled = F(sum(row[0] for row in rows), sum(row[0] + row[1] for row in rows))
baseline = brier(rows, (pooled, pooled))
candidate = brier(rows, mode_rates)
a, b = full_contrast(world_a), full_contrast(world_b)
text, voice = rows
per_invite = F(text[0] - voice[0], 100)
lower = per_invite - F(voice[2], 100)
upper = per_invite + F(text[2], 100)
assert baseline == F(1, 4) and candidate == F(6, 25)
assert mode_rates == (F(3, 5), F(2, 5))
assert a == F(2, 5) and b == -F(4, 25)
assert lower == -F(7, 25) and upper == F(13, 25)
print('Identical observable counts (disclosure, nondisclosure, missing) per 100:')
print(f'Text: {text}; voice: {voice}')
print(f'Expected Brier loss on fresh completed answers: pooled={float(baseline):.3f}, mode-aware={float(candidate):.3f}')
print(f'Text minus voice among respondents: {float(mode_rates[0] - mode_rates[1]):+.1%}')
print(f'Text minus voice in recorded disclosures per invitation: {float(per_invite):+.1%}')
print(f'Text minus voice if all supplied an answer: world A={float(a):+.1%}, world B={float(b):+.1%}')
print(f'Sharp bounds without assumptions on missing answers: [{float(lower):+.1%}, {float(upper):+.1%}]')
