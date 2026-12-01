from collections import defaultdict
from fractions import Fraction as F
from itertools import product


def stage(times, success):
    return [(time, ok, weight * prob)
            for time, weight in times
            for ok, prob in ((True, success), (False, 1 - success))]


lexical = stage([(200, F(1, 2)), (240, F(1, 2))], F(9, 10))
output = stage([(100, F(1, 2)), (120, F(1, 2))], F(19, 20))
normal = [(0, True, F(1))]
deficit = stage([(80, F(1, 2)), (160, F(1, 2))], F(4, 5))


def combine(*stages):
    pmf = defaultdict(F)
    for trial in product(*stages):
        time = sum(part[0] for part in trial)
        correct = all(part[1] for part in trial)
        mass = F(1)
        for part in trial:
            mass *= part[2]
        pmf[time, correct] += mass
    assert sum(pmf.values()) == 1
    return dict(pmf)


def naming(locus, affected, bypass=False):
    lex = [lexical, deficit if affected and locus == 'lexical' else normal]
    out = [output, deficit if affected and locus == 'output' else normal]
    return combine(*(out if bypass else lex + out))


def tv(p, q):
    return sum(abs(p.get(k, 0) - q.get(k, 0)) for k in p.keys() | q.keys()) / 2


def mean_rt(p):
    return sum(t * mass for (t, ok), mass in p.items())


def accuracy(p):
    return sum(mass for (t, ok), mass in p.items() if ok)


for affected in (False, True):
    p = naming('lexical', affected)
    q = naming('output', affected)
    distance = tv(p, q)
    assert distance == 0
    print(f'Ordinary naming, affected={affected}: joint RT/accuracy TV = {distance} over {len(p)} outcomes')

for bypass in (False, True):
    for locus in ('lexical', 'output'):
        control = naming(locus, False, bypass)
        affected = naming(locus, True, bypass)
        rt_gap = mean_rt(affected) - mean_rt(control)
        acc_gap = accuracy(affected) - accuracy(control)
        expected = (0, F(0)) if bypass and locus == 'lexical' else (120, F(-19, 100) if bypass else F(-171, 1000))
        assert (rt_gap, acc_gap) == expected
        print(f'Bypass={bypass}, deficit locus={locus}: affected minus control = {rt_gap} ms, {float(100 * acc_gap):+.1f} percentage points correct')

assert tv(naming('lexical', True, True), naming('output', True, True)) == 1
print('Affected group under ideal lexical bypass: joint RT/accuracy TV = 1')
print('Ordinary naming gives identical likelihoods under both loci for every sample size.')
