"""Check the ice VI/XIX supercell selection rule and a synthetic counterexample.

The scattering weights and positions are illustrative. They are not a
structural model or a refinement of ice XIX.
"""

import argparse
import json
from fractions import Fraction
from urllib.error import URLError
from urllib.request import Request, urlopen


SOURCES = {
    "10.1038/s42004-020-00349-2": "Open questions on the structures of crystalline water ices",
    "10.1038/s41467-021-23399-z": "Structure and nature of ice XIX",
    "10.1038/s41467-021-21351-9": "Experimental evidence for the existence of a second partially-ordered phase of ice VI",
}
QUARTER_TURN_PHASES = ((1, 0), (0, 1), (-1, 0), (0, -1))


def structure_factor(sites, h, k):
    """Return real and imaginary parts, with x and y in quarter-cell units."""
    real = imaginary = 0
    for x, y, weight in sites:
        phase_real, phase_imaginary = QUARTER_TURN_PHASES[(h*x + k*y) % 4]
        real += weight * phase_real
        imaginary += weight * phase_imaginary
    return real, imaginary


def exact_check():
    # A=a+b, B=-a+b, C=c, with parent a=(A-B)/2 and b=(A+B)/2.
    # Translation by parent b therefore adds (2,2) in quarter-cell units.
    motif = [(0, 0, Fraction(1)), (1, 0, Fraction(1, 2))]
    repeated = motif + [(x + 2, y + 2, weight) for x, y, weight in motif]
    for h in range(4):
        for k in range(4):
            parent_reciprocal = all(
                index.denominator == 1
                for index in (Fraction(h-k, 2), Fraction(h+k, 2))
            )
            if parent_reciprocal != ((h+k) % 2 == 0):
                raise ValueError("Incorrect parent reciprocal-lattice criterion")
            factor = 2 if parent_reciprocal else 0
            expected = tuple(factor * part for part in structure_factor(motif, h, k))
            if structure_factor(repeated, h, k) != expected:
                raise ValueError("Translation selection rule failed")
    print("All 16 phase residue pairs passed. Parent repeats vanish for odd h+k.")

    # O starts at (0,0) and (2,2). Move only those sites, in opposite
    # directions along A. H/D average density remains translated exactly.
    o_distorted = [(1, 0, Fraction(1)), (1, 2, Fraction(1))]
    d_unchanged = [repeated[1], repeated[3]]
    d_factor = structure_factor(d_unchanged, 1, 0)
    distorted_factor = structure_factor(o_distorted + d_unchanged, 1, 0)
    if d_factor != (0, 0) or distorted_factor != (0, 2):
        raise ValueError("Unexpected displacement-witness amplitude")
    intensity = sum(part**2 for part in distorted_factor)
    if intensity != 4:
        raise ValueError("Unexpected displacement-witness intensity")
    print("Synthetic (1,0,0): parent I=0, O-distorted I=4, D amplitude=0.")


def check_sources():
    for doi, title in SOURCES.items():
        request = Request(
            f"https://api.openalex.org/works/https://doi.org/{doi}",
            headers={"User-Agent": "PHYS-21168-spec-audit/1.0"},
        )
        with urlopen(request, timeout=15) as response:
            record = json.load(response)
        if record["doi"].casefold() != f"https://doi.org/{doi}" or not record["display_name"].casefold().startswith(title.casefold()):
            raise ValueError(f"DOI/title mismatch for {doi}")
        print(f"OpenAlex confirmed {doi}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    exact_check()
    if not args.offline:
        try:
            check_sources()
        except (URLError, TimeoutError, ValueError, KeyError) as exc:
            parser.exit(1, f"Live OpenAlex check failed: {exc}\n")


if __name__ == "__main__":
    main()
