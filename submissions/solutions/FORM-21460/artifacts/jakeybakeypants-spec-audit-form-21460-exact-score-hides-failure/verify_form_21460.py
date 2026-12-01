from fractions import Fraction


def success_rate(outcomes):
    return Fraction(sum(outcomes), len(outcomes))


def main():
    # Two equally weighted player contexts with ten fixed sessions each.
    # A one means the entertainment agent met the session objective.
    balanced = ((1,) * 9 + (0,), (1,) * 9 + (0,))
    uneven = ((1,) * 10, (1,) * 8 + (0,) * 2)
    threshold = Fraction(9, 10)
    results = {}
    for label, contexts in (("balanced", balanced), ("uneven", uneven)):
        rates = tuple(success_rate(outcomes) for outcomes in contexts)
        pooled = success_rate(contexts[0] + contexts[1])
        worst = min(rates)
        results[label] = (pooled, worst)
        print(f"{label}: context rates {rates[0]}, {rates[1]}; pooled {pooled}; worst {worst}; pooled pass {pooled >= threshold}; per-context pass {worst >= threshold}")

    assert results["balanced"][0] == results["uneven"][0] == threshold
    assert results["balanced"][1] >= threshold > results["uneven"][1]
    gap = results["balanced"][1] - results["uneven"][1]
    assert gap == Fraction(1, 10)
    print(f"Exact pooled scores are identical. Worst-context gap: {100 * gap} percentage points.")
    print("The threshold and outcome table demonstrate two readings of the written criteria.")


if __name__ == "__main__":
    main()
