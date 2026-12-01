from random import Random


def make_cohort(seed, first_id):
    rng = Random(seed)
    outcomes = [0, 1] * 200
    rng.shuffle(outcomes)
    noisy_rows = set(rng.sample(range(len(outcomes)), len(outcomes) // 4))
    return [
        (first_id + index, outcome ^ int(index in noisy_rows), outcome)
        for index, outcome in enumerate(outcomes)
    ]


def accuracy(cohort, predict):
    return sum(predict(case_id, signal) == outcome
               for case_id, signal, outcome in cohort) / len(cohort)


def baseline(case_id, signal):
    return signal


public_cohort = make_cohort(seed=20727, first_id=0)
held_out_cohort = make_cohort(seed=813, first_id=400)
public_answers = {case_id: outcome for case_id, _, outcome in public_cohort}


def lookup(case_id, signal):
    return public_answers.get(case_id, 0)


public_baseline = accuracy(public_cohort, baseline)
public_lookup = accuracy(public_cohort, lookup)
held_out_baseline = accuracy(held_out_cohort, baseline)
held_out_lookup = accuracy(held_out_cohort, lookup)
assert len(public_cohort) == len(held_out_cohort) == 400
assert set(public_answers).isdisjoint(row[0] for row in held_out_cohort)
assert (public_baseline, public_lookup) == (0.75, 1.0)
assert (held_out_baseline, held_out_lookup) == (0.75, 0.5)
print('Illustrative deterministic benchmark for the written criterion')
print(f'Public cohort: baseline {public_baseline:.0%}, lookup {public_lookup:.0%}')
print(f'Held-out cohort: baseline {held_out_baseline:.0%}, lookup {held_out_lookup:.0%}')
print(f'Lookup advantage changes from {100 * (public_lookup - public_baseline):+.0f} to {100 * (held_out_lookup - held_out_baseline):+.0f} percentage points')
