from fractions import Fraction


def make_world(transferable):
    rows = []
    for selected in (0, 1):
        for rank in range(100):
            if transferable:
                civilian = int(rank < 20)
                defense_style = int(rank < 80)
            elif selected:
                civilian = 1
                defense_style = int(rank < 80)
            else:
                civilian = int(rank < 20)
                defense_style = 0
            rows.append((selected, civilian, defense_style))
    return rows


def observed_records(rows):
    return [(selected, defense_style if selected else civilian)
            for selected, civilian, defense_style in rows]


def observed_rate(records, selected):
    outcomes = [outcome for group, outcome in records if group == selected]
    return Fraction(sum(outcomes), len(outcomes))


def policy_rate(rows, policy):
    return Fraction(sum(row[policy + 1] for row in rows), len(rows))


def main():
    worlds = [make_world(True), make_world(False)]
    records = observed_records(worlds[0])
    assert records == observed_records(worlds[1])
    assert len(records) == 200

    civilian_score = observed_rate(records, 0)
    defense_score = observed_rate(records, 1)
    # The illustrative baseline chooses either policy with equal probability.
    proxy_baseline = (civilian_score + defense_score) / 2
    proxy_gain = defense_score - proxy_baseline
    assert proxy_gain == Fraction(3, 10)
    print(f'Identical observed records in both worlds: {len(records)}')
    print(f'Observed-cohort proxy: {defense_score:.0%} vs {proxy_baseline:.0%} baseline, gain {100 * float(proxy_gain):+.0f} pp')

    true_gains = []
    for label, rows in zip(('Transferable benefit', 'Selection-driven reversal'), worlds):
        civilian = policy_rate(rows, 0)
        defense = policy_rate(rows, 1)
        baseline = (civilian + defense) / 2
        gain = defense - baseline
        true_gains.append(gain)
        print(f'{label}: rollout {defense:.0%} vs {baseline:.0%} baseline, gain {100 * float(gain):+.0f} pp')
    assert true_gains == [Fraction(3, 10), Fraction(-1, 10)]


if __name__ == '__main__':
    main()
