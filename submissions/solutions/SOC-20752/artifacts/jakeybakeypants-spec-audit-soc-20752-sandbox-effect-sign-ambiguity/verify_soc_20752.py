from fractions import Fraction


def make_world(no_offer_rate_for_offered, offer_rate_for_unoffered):
    rows = []
    for jurisdiction in range(2):
        for baseline in (0, 1):
            for offer in (0, 1):
                for rank in range(10):
                    case_id = (jurisdiction, baseline, offer, rank)
                    y0 = int(rank < (no_offer_rate_for_offered if offer else 4))
                    y1 = int(rank < (8 if offer else offer_rate_for_unoffered))
                    rows.append((case_id, baseline, baseline, offer, y0, y1))
    return rows


def observed(rows):
    return [(case_id, pre1, pre2, offer, y1 if offer else y0)
            for case_id, pre1, pre2, offer, y0, y1 in rows]


def difference_in_differences(panel):
    changes = []
    for arm in (0, 1):
        values = [post - pre2 for _, _, pre2, offer, post in panel if offer == arm]
        changes.append(Fraction(sum(values), len(values)))
    return changes[1] - changes[0]


def effect(rows):
    return Fraction(sum(y1 - y0 for _, _, _, _, y0, y1 in rows), len(rows))


def pp(value):
    return f'{100 * float(value):+.0f} pp'


def main():
    beneficial = make_world(4, 8)
    harmful = make_world(9, 1)
    lower = make_world(10, 0)
    upper = make_world(0, 10)
    panel = observed(beneficial)
    assert panel == observed(harmful) == observed(lower) == observed(upper)
    for jurisdiction in range(2):
        for baseline in (0, 1):
            stratum = [row for row in panel if row[0][:2] == (jurisdiction, baseline)]
            assert difference_in_differences(stratum) == Fraction(2, 5)
    did = difference_in_differences(panel)
    assert did == effect(beneficial) == Fraction(2, 5)
    assert effect(harmful) == Fraction(-1, 5)
    known = sum(post if offer else -post for _, _, _, offer, post in panel)
    n = len(panel)
    n_offered = sum(offer for _, _, _, offer, _ in panel)
    lo = Fraction(known - n_offered, n)
    hi = Fraction(known + n - n_offered, n)
    assert (lo, hi) == (effect(lower), effect(upper))
    assert (lo, hi) == (Fraction(-3, 10), Fraction(7, 10))
    print(f'{n} identical observed project records in all four worlds, including two pre-period outcomes')
    print(f'Observed difference-in-differences: {pp(did)} overall and in every jurisdiction-by-baseline stratum')
    print(f'True cohort-average offer effect: {pp(effect(beneficial))} in one world, {pp(effect(harmful))} in another')
    print(f'Sharp bounds from the observed records alone: [{pp(lo)}, {pp(hi)}], with both endpoints attained')


if __name__ == '__main__':
    main()
