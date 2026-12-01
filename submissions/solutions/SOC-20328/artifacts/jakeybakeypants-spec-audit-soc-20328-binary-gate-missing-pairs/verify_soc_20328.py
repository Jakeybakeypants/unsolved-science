from fractions import Fraction


def observed_panel(panel, accessible_ids):
    return tuple((i, *panel[i]) for i in accessible_ids)


def paired_change(pairs):
    return Fraction(sum(after - before for before, after in pairs), len(pairs))


def main():
    # A pass means intake can be completed without choosing male or female.
    observed = [(1, 1)] * 30 + [(0, 1)] * 10 + [(0, 0)] * 10
    roster_size = 100
    accessible_ids = tuple(range(len(observed)))
    missing = roster_size - len(observed)
    gain_world = observed + [(0, 1)] * missing
    loss_world = observed + [(1, 0)] * missing
    assert len(gain_world) == len(loss_world) == roster_size
    assert observed_panel(gain_world, accessible_ids) == observed_panel(loss_world, accessible_ids)
    reviewed_change = paired_change(observed)
    reviewed_net = sum(after - before for before, after in observed)
    possible = {
        Fraction(reviewed_net + after_passes - before_passes, roster_size)
        for before_passes in range(missing + 1)
        for after_passes in range(missing + 1)
    }
    lo, hi = min(possible), max(possible)
    assert reviewed_change == Fraction(1, 5)
    assert lo == paired_change(loss_world) == Fraction(-2, 5)
    assert hi == paired_change(gain_world) == Fraction(3, 5)
    assert Fraction(0) in possible
    print(f'Identical review evidence: {len(observed)}/{roster_size} paired programs, 30 before passes, 40 after passes')
    print(f'Reproducible complete-case change: {100 * float(reviewed_change):+.0f} percentage points')
    print(f'Full-roster change, loss world: {100 * float(lo):+.0f} percentage points')
    print(f'Full-roster change, gain world: {100 * float(hi):+.0f} percentage points')
    print(f'Sharp bounds: [{100 * float(lo):+.0f}, {100 * float(hi):+.0f}] percentage points; {len(possible)} attainable values')


if __name__ == '__main__':
    main()
