from fractions import Fraction

populations = (9000, 1000)
results = {
    'baseline': (900, 200),
    'policy A': (720, 240),
    'policy B': (1035, 150),
}

def scores(counts):
    rates = tuple(Fraction(c, n) for c, n in zip(counts, populations))
    return Fraction(sum(counts), sum(populations)), max(rates)

def pct(rate):
    return f'{float(100 * rate):.2f}%'

baseline = scores(results['baseline'])
verdicts = {}
print('Same fixed outcomes and baseline; lower burden is better.')
for name, counts in results.items():
    overall, worst = scores(counts)
    smaller_group = Fraction(counts[1], populations[1])
    print(f'{name}: overall={pct(overall)}, worst-group={pct(worst)}, smaller-group={pct(smaller_group)}')
    if name != 'baseline':
        verdicts[name] = (overall < baseline[0], worst < baseline[1])
        print(f'  strictly beats baseline: overall={verdicts[name][0]}, worst-group={verdicts[name][1]}')

assert verdicts == {'policy A': (True, False), 'policy B': (False, True)}
assert results['policy A'][1] - results['baseline'][1] == 40
print('Reversal verified: the aggregate-only winner adds 40 adverse events in the smaller group.')
