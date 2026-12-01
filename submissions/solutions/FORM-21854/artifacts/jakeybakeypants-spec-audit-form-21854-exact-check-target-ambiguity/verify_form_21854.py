from fractions import Fraction


def main():
    documents = tuple(range(64))
    reference = documents
    candidate = documents[::-1]
    relevant = reference[0]

    for label, ranking in (("reference", reference), ("candidate", candidate)):
        set_error = len(set(ranking) ^ set(reference))
        top_one_error = int(ranking[0] != relevant)
        reciprocal_rank = Fraction(1, ranking.index(relevant) + 1)
        print(f"{label}: exact set error={set_error}, exact top-one error={top_one_error}, reciprocal rank={reciprocal_rank}")

    assert set(candidate) == set(reference)
    assert candidate[0] != relevant
    assert Fraction(1, candidate.index(relevant) + 1) == Fraction(1, 64)
    print("With a zero-error threshold, exact set equality accepts the candidate and exact top-one agreement rejects it.")


if __name__ == "__main__":
    main()
