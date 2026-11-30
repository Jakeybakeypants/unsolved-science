"""Exact witness for the numerator ambiguity in FORM-21261.

For the corrected F(x)=1/(exp(x)+exp(-x)-2), put
A(t)=sum(2*t**k/(2*k+2)!, k>=0), t=x**2. Then x**2 F(x)=1/A(t).
A(t)>1 for t>0. In (1-t/12)A(t)-1 the linear term cancels, and
each coefficient for k>=2 is negative because (2k+2)(2k+1)>12.
Consequently 1/x**2-1/12 < F(x) < 1/x**2 for x>0.
Since (A(t)-1)/t -> 1/12 as t -> 0, the deficit tends to 1/12.
Thus the feasible real constants are exactly [1/12,infinity), even
on the original interval (0,1).

For the literal L(x)=exp(-x)*F(x), the identity
x*(1/x**2-L(x)) = (1-exp(-x))/x + x*exp(-x)*(1/x**2-F(x))
shows the scaled deficit tends to 1 as x -> 0+. No finite c works.
The finite witness below independently rejects c=1/12 for L.
"""
import argparse
from fractions import Fraction
import json
from math import factorial
from urllib.error import URLError
from urllib.request import urlopen


WORK = "W2378988246"


def check_openalex():
    with urlopen(f"https://api.openalex.org/works/{WORK}", timeout=15) as response:
        work = json.load(response)
    if (
        work["id"] != f"https://openalex.org/{WORK}"
        or work["display_name"].strip().casefold() != "solving an open problem for inequalities"
        or work["publication_year"] != 2006
    ):
        raise ValueError("Unexpected OpenAlex work")
    print(f"OpenAlex confirmed {WORK} (2006)")


def check_witness():
    x = Fraction(1, 2)
    c = Fraction(1, 12)
    lower_target = 1 / x**2 - c
    upper_target = 1 / x**2

    # Taylor sum through degree 4. From degree 5 onward each
    # next term is at most x/6 times the preceding term.
    exp_lower = sum(x**k / factorial(k) for k in range(5))
    exp_upper = exp_lower + (x**5 / factorial(5)) / (1 - x / 6)
    literal_upper = 1 / (exp_lower - 1)**2

    # y/(y-1)^2 has derivative -(y+1)/(y-1)^3 for y>1.
    corrected_lower = exp_upper / (exp_upper - 1)**2
    corrected_upper = exp_lower / (exp_lower - 1)**2
    if not literal_upper < lower_target < corrected_lower < corrected_upper < upper_target:
        raise ValueError("The exact enclosures did not distinguish the two formulas")

    print(f"x={x}, c={c}, lower target={lower_target}, upper target={upper_target}")
    print(f"Literal value < {literal_upper} < {lower_target}")
    print(f"Corrected value lies between {corrected_lower} and {corrected_upper}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="Run the exact witness only")
    args = parser.parse_args()
    check_witness()
    if not args.offline:
        try:
            check_openalex()
        except (URLError, TimeoutError, KeyError, ValueError) as error:
            parser.exit(1, f"Live OpenAlex check failed: {error}\n")


if __name__ == "__main__":
    main()
