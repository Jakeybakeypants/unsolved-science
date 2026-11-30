#!/usr/bin/env python3
"""Exact synthetic B- and C-regime identifiability fixture in SI units."""

import argparse
import json
from fractions import Fraction
from urllib.request import Request, urlopen

DOI = "10.4028/www.scientific.net/ddf.309-310.1"
TITLE = "Recent Advances and Unsolved Problems of Grain Boundary Diffusion"


def observables(parameters):
    segregation, width, diffusivity = parameters
    return segregation * width * diffusivity, diffusivity, width


def verify_fixture():
    reference = (4, Fraction("0.5e-9"), Fraction("2e-15"))
    wrong_diffusivity = (8, Fraction("0.5e-9"), Fraction("1e-15"))
    wrong_segregation = (2, Fraction("1e-9"), Fraction("2e-15"))
    expected = (Fraction("4e-24"), Fraction("2e-15"), Fraction("0.5e-9"))
    if observables(reference) != expected:
        raise AssertionError("Reference observables differ from the expected values")

    cases = (reference, wrong_diffusivity, wrong_segregation)
    verdicts = []
    for count in range(1, len(expected) + 1):
        verdicts.append(tuple(observables(case)[:count] == expected[:count] for case in cases))
    if verdicts != [(True, True, True), (True, False, True), (True, False, False)]:
        raise AssertionError("Unexpected acceptance verdicts")

    triple_product, diffusivity, width = expected
    segregation_width = triple_product / diffusivity
    segregation = segregation_width / width
    if segregation_width != Fraction("2e-9") or segregation != reference[0]:
        raise AssertionError("Anchored inverse failed")

    print("Shared B-regime triple product: 4e-24 m^3/s")
    print("Case order: reference, wrong diffusivity, wrong segregation")
    for label, result in zip(("B", "B + C", "B + C + independent width"), verdicts):
        print(f"{label}: {result}")
    print(f"Anchored segregation factor: {segregation}")


def verify_openalex():
    request = Request(
        f"https://api.openalex.org/works/https://doi.org/{DOI}",
        headers={"User-Agent": "PHYS-20815-submission-audit/1.0"},
    )
    with urlopen(request, timeout=15) as response:
        work = json.load(response)
    if (work["doi"].casefold() != f"https://doi.org/{DOI}"
            or work["display_name"].casefold() != TITLE.casefold()):
        raise ValueError("OpenAlex DOI or title differs from the expected publication")
    print(f"OpenAlex verified: {work['id']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="Run only the exact fixture")
    options = parser.parse_args()
    verify_fixture()
    if not options.offline:
        try:
            verify_openalex()
        except (OSError, ValueError, KeyError, AttributeError) as error:
            parser.exit(1, f"Live OpenAlex verification failed: {error}\n")


if __name__ == "__main__":
    main()
