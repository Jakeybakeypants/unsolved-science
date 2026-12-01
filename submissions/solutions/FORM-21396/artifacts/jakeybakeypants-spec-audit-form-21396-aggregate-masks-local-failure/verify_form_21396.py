from fractions import Fraction


def main():
    group_sizes = (100, 10)
    successes = {"A": (100, 0), "B": (91, 9), "C": (89, 10)}
    pooled = {
        policy: Fraction(sum(counts), sum(group_sizes))
        for policy, counts in successes.items()
    }
    worst_group = {
        policy: min(Fraction(count, size) for count, size in zip(counts, group_sizes))
        for policy, counts in successes.items()
    }
    pooled_winners = {policy for policy, score in pooled.items() if score == max(pooled.values())}
    local_winners = {policy for policy, score in worst_group.items() if score == max(worst_group.values())}

    assert pooled_winners == {"A", "B"}
    assert pooled["A"] == pooled["B"] == Fraction(10, 11)
    assert local_winners == {"B"}
    assert worst_group["A"] == 0
    assert worst_group["B"] == Fraction(9, 10)

    for policy in successes:
        print(f"Policy {policy}: pooled={pooled[policy]}, worst-group={worst_group[policy]}")
    print(f"Exact pooled maximizers: {', '.join(sorted(pooled_winners))}")
    print(f"Exact worst-group maximizer: {', '.join(sorted(local_winners))}")
    print(f"Worst-group gap between pooled maximizers: {100 * (worst_group['B'] - worst_group['A'])} percentage points")


if __name__ == "__main__":
    main()
