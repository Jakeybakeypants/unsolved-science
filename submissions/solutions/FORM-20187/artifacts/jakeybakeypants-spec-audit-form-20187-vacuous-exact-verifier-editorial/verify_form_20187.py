from fractions import Fraction
import math
import cmath

# Minimal model of the contract stated in verification.criteria:
# 'exact algebraic/numeric verification with zero approximation'.
# The spec names no target statement, no input schema and no reference value,
# so the only checkable content is: does an exact identity hold?

def exact_numeric_verifier(payload):
    lhs = Fraction(payload['lhs'])
    rhs = Fraction(payload['rhs'])
    return lhs == rhs


def lcg(seed):
    state = seed
    while True:
        state = (1103515245 * state + 12345) % (2 ** 31)
        yield state / 2 ** 31


def main():
    # PART 1: a vacuous identity passes for FORM-20187 and for any other id.
    # Nothing in the criteria ties the payload to the source paper.
    vacuous = {'lhs': '1/2', 'rhs': '3/6'}
    ids = ['FORM-20187', 'FORM-00001', 'MATH-00001', 'BIO-12345', 'CHEM-99999']
    results = {pid: exact_numeric_verifier(vacuous) for pid in ids}
    print('Part 1: vacuous claim 1/2 == 3/6 verified for each problem id:')
    for pid, ok in results.items():
        print('  ', pid, ok)
    assert all(results.values())
    print('  Verdict is independent of problem_id: nothing links the payload to the source.')

    # PART 2: a genuine signal-processing identity (Parseval for a DFT of
    # real sensor-like samples) cannot pass zero-approximation checking in floats.
    n = 16
    trials = 200
    gen = lcg(20187)
    exact_hits = 0
    max_rel_err = 0.0
    for _ in range(trials):
        x = [next(gen) - 0.5 for _ in range(n)]
        spec = [sum(x[t] * cmath.exp(-2j * math.pi * k * t / n) for t in range(n)) for k in range(n)]
        e_time = math.fsum(v * v for v in x)
        e_freq = math.fsum(abs(c) ** 2 for c in spec) / n
        payload = {'lhs': repr(e_time), 'rhs': repr(e_freq)}
        if exact_numeric_verifier({'lhs': Fraction(e_time), 'rhs': Fraction(e_freq)}):
            exact_hits += 1
        max_rel_err = max(max_rel_err, abs(e_time - e_freq) / e_time)
    print('Part 2: Parseval identity on %d random 16-sample signals:' % trials)
    print('   exact-equality passes: %d / %d' % (exact_hits, trials))
    print('   max relative error: %.3e' % max_rel_err)
    assert exact_hits < trials

    s = 0.0
    for _ in range(10):
        s += 0.1
    ok = exact_numeric_verifier({'lhs': Fraction(s), 'rhs': Fraction(1)})
    print('   ten additions of 0.1 == 1 exactly? %s (value %r)' % (ok, s))
    assert not ok

    # PART 3: a trivially true Lean-style proof string also fits the criteria text.
    trivial_lean = 'theorem t : 1 + 1 = 2 := rfl'
    print('Part 3: trivial formal proof fits criteria text, no content tie:', repr(trivial_lean))
    print('CONCLUSION: the tier1_formal / exact_numeric_verifier contract accepts vacuous')
    print('claims for this editorial while rejecting real signal-processing claims.')


main()
