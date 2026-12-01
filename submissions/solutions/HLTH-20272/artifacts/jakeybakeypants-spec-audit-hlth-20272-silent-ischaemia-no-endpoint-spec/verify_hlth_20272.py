import math
import random

STATEMENT = 'Peer-reviewed open frontier (2020, 13 citations) in Medicine & Clinical Sciences > Cardiology & Cardiovascular Medicine. Ready for anti-loophole formalization, benchmarking, or verifiable breakthroughs.'
CRITERIA = 'Two-stage validation: reproducible in-silico / analytical screening followed by experimental lab confirmation or expert review.'
TITLE = 'Old unsolved problems: when and how to treat silent ischaemia'


def part1_text_audit():
    blob = (TITLE + ' ' + STATEMENT + ' ' + CRITERIA).lower()
    needed = ['endpoint', 'population', 'threshold', 'hazard', 'follow-up', 'comparator',
              'effect size', 'metric', 'sensitivity', 'screening test', 'significance']
    missing = [k for k in needed if k not in blob]
    has_digit_in_criteria = any(c.isdigit() for c in CRITERIA)
    disjunctive = ' or ' in CRITERIA
    print('[1] Missing quantitative spec elements:', missing)
    print('[1] Criteria contain any numeric threshold:', has_digit_in_criteria)
    print('[1] Final acceptance gate is disjunctive (lab OR expert review):', disjunctive)
    assert len(missing) == len(needed)
    assert not has_digit_in_criteria
    assert disjunctive


def risk(pulse, h, t):
    return 1.0 - math.exp(-(pulse + h * t))


def part2_endpoint_dependence():
    # (A_pulse, A_hazard/yr, B_pulse, B_hazard/yr): A = routine revascularisation, B = conservative.
    # Same underlying patients and same underlying event processes; only endpoint/horizon labels differ.
    ep = {
        'death': (0.005, 0.015, 0.0, 0.015),
        'mi_incl_periprocedural': (0.020, 0.012, 0.0, 0.020),
        'mi_spontaneous_only': (0.0, 0.012, 0.0, 0.020),
        'urgent_revasc': (0.0, 0.008, 0.0, 0.025),
        'death_or_mi': (0.025, 0.027, 0.0, 0.035),
        'death_or_spont_mi': (0.005, 0.027, 0.0, 0.035),
        'death_mi_urgent_revasc': (0.025, 0.035, 0.0, 0.060),
    }
    horizons = [1, 3, 5, 10]
    wins = 0
    losses = 0
    ties = 0
    flips = []
    print('[2] Risk(A=treat) vs Risk(B=conservative) by endpoint and horizon (years)')
    for name, (ap, ah, bp, bh) in ep.items():
        verdicts = []
        row = []
        for t in horizons:
            ra = risk(ap, ah, t)
            rb = risk(bp, bh, t)
            if ra < rb - 1e-9:
                v = 'TREAT-WINS'
                wins += 1
            elif rb < ra - 1e-9:
                v = 'TREAT-LOSES'
                losses += 1
            else:
                v = 'TIE'
                ties += 1
            verdicts.append(v)
            row.append('%2dy %.4f/%.4f %s' % (t, ra, rb, v))
        print('   ', name.ljust(24), ' | '.join(row))
        if 'TREAT-WINS' in verdicts and 'TREAT-LOSES' in verdicts:
            flips.append(name)
    total = wins + losses + ties
    print('[2] treat wins in %d, loses in %d, ties in %d of %d endpoint-horizon cells' % (wins, losses, ties, total))
    print('[2] Endpoints whose verdict flips with horizon alone:', flips)
    assert wins > 0 and losses > 0
    assert len(flips) >= 1


def fwer(seed, reps=10000, m=12, rho=0.5):
    r = random.Random(seed)
    a = math.sqrt(rho)
    b = math.sqrt(1.0 - rho)
    hit = 0
    for _ in range(reps):
        g = r.gauss(0, 1)
        mx = 0.0
        for _k in range(m):
            z = abs(a * g + b * r.gauss(0, 1))
            if z > mx:
                mx = z
        if mx > 1.96:
            hit += 1
    return hit / reps


def part3_forking_paths():
    rates = [fwer(s) for s in (1, 2, 3)]
    print('[3] Null (zero true effect) chance that SOME of 12 unspecified endpoint/horizon choices is p<0.05:', ['%.3f' % x for x in rates])
    print('[3] Nominal single-endpoint false positive rate: 0.050')
    assert all(x > 0.15 for x in rates)


def main():
    part1_text_audit()
    part2_endpoint_dependence()
    part3_forking_paths()
    print('CONCLUSION: HLTH-20272 has no fixed endpoint, horizon, population, comparator or threshold.')
    print('The same data can be declared pass or fail by endpoint choice, and a null effect passes ~20%+ of the time by picking the best endpoint.')
    print('The criteria also gate on lab confirmation OR expert review, and the verifier repo is pending, so nothing machine-checkable exists.')


main()
