from fractions import Fraction


def metrics(days, deadline):
    n = len(days)
    mean = Fraction(sum(days), n)
    miss_rate = Fraction(sum(day > deadline for day in days), n)
    tardiness = Fraction(sum(max(day - deadline, 0) for day in days), n)
    return mean, miss_rate, tardiness


def main():
    deadline = 105
    # Enumerate all 100 equally likely scenarios in a stylized project model.
    # Both policies are scored on the same scenario indices.
    baseline = [99 if i < 95 else 119 for i in range(100)]
    candidate = [90 if i < 90 else 140 for i in range(100)]
    b_mean, b_miss, b_late = metrics(baseline, deadline)
    c_mean, c_miss, c_late = metrics(candidate, deadline)
    assert (b_mean, c_mean) == (100, 95)
    assert (b_miss, c_miss) == (Fraction(1, 20), Fraction(1, 10))
    assert (b_late, c_late) == (Fraction(7, 10), Fraction(7, 2))
    print('Exact enumeration of a stylized project model; not a deployed verifier test')
    print(f'Mean completion: {b_mean} -> {c_mean} days ({float(1 - c_mean / b_mean):.0%} improvement)')
    print(f'Deadline miss rate at day {deadline}: {float(b_miss):.0%} -> {float(c_miss):.0%}')
    print(f'Mean tardiness: {float(b_late):.1f} -> {float(c_late):.1f} days ({c_late / b_late}x)')
    print(f'Strict baseline beat if minimizing mean completion: {c_mean < b_mean}')
    print(f'Strict baseline beat if minimizing deadline miss rate: {c_miss < b_miss}')


if __name__ == '__main__':
    main()
