from fractions import Fraction

# Both models have the same two accessible worlds and the same physical dynamics.
# The first world is the conscious reference; the second is its physical duplicate.
models = {'no_zombie': (True, True), 'zombie': (True, False)}

def transcript_law(model, rounds=8):
    # The protocol sees only physical observations, not the phenomenal labels.
    law = {(): Fraction(1)}
    for _ in range(rounds):
        updated = {}
        for history, mass in law.items():
            action = sum(history) % 2
            p_one = Fraction(1 + 2 * action, 4)
            updated[history + (0,)] = mass * (1 - p_one)
            updated[history + (1,)] = mass * p_one
        law = updated
    return law

assert all(labels[0] for labels in models.values())
verdicts = [not labels[1] for labels in models.values()]
p, q = map(transcript_law, models.values())
assert sum(p.values()) == sum(q.values()) == 1
assert len(set(p.values())) > 1
tv = sum(abs(p.get(h, 0) - q.get(h, 0)) for h in p.keys() | q.keys()) / 2
best_accuracy = (1 + tv) / 2
assert verdicts == [False, True] and tv == 0 and best_accuracy == Fraction(1, 2)
print(f'Opposite possibility verdicts: {verdicts}')
print(f'Adaptive measurement transcripts: {len(p)}; exact total variation: {tv}')
print(f'Maximum transcript-based decision accuracy under equal priors: {best_accuracy}')
