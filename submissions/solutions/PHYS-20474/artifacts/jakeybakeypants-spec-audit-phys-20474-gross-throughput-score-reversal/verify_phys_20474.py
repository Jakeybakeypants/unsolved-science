from random import Random

SEED = 20474
HORIZON = 12000
LOT_SIZE = 100

rng = Random(SEED)
inspection_draws = []
for _ in range(HORIZON // LOT_SIZE):
    lot = list(range(LOT_SIZE))
    rng.shuffle(lot)
    inspection_draws.extend(lot)


def simulate(cycle_ticks, reject_threshold):
    completed = HORIZON // cycle_ticks
    rejected = sum(draw < reject_threshold for draw in inspection_draws[:completed])
    return completed, completed - rejected, rejected


baseline = simulate(2, 5)
candidate = simulate(1, 60)
assert baseline == (6000, 5700, 300)
assert candidate == (12000, 4800, 7200)

print(f'Illustrative manufacturing benchmark: seed={SEED}, horizon={HORIZON} ticks')
for name, (gross, good, rejected) in [('baseline', baseline), ('candidate', candidate)]:
    print(f'{name}: gross={gross}, conforming={good}, rejected={rejected}, reject fraction={rejected / gross:.1%}')

for index, metric in enumerate(('gross throughput', 'conforming throughput')):
    reference, result = baseline[index], candidate[index]
    change = (result - reference) / reference
    verdict = 'PASS' if result > reference else 'FAIL'
    print(f'{metric}: {reference / HORIZON:.3f} -> {result / HORIZON:.3f} units/tick ({change:+.2%}); {verdict} under strict baseline comparison')

assert candidate[0] > baseline[0] and candidate[1] < baseline[1]
print('Specification witness: changing only the unbound scoring observable reverses acceptance.')
print('This is a counterexample to a unique reading of the published criterion, not a run of the listed verifier.')
