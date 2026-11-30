import argparse
from fractions import Fraction
import json
from urllib.request import urlopen


def check_source():
    parser = argparse.ArgumentParser(description="Reproduce the exact synthetic witness.")
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        with urlopen("https://api.openalex.org/works/W2163916287", timeout=20) as response:
            work = json.load(response)
        assert work["id"] == "https://openalex.org/W2163916287"
        assert "Cancún Adaptation Framework" in work["display_name"]
        print(work["display_name"])


def coupling(joint_loss):
    half = Fraction(1, 2)
    return (joint_loss, half - joint_loss, half - joint_loss, joint_loss)


if __name__ == "__main__":
    check_source()
    probabilities = (Fraction(0), Fraction(1, 4), Fraction(1, 2))
    for probability in probabilities:
        mass = coupling(probability)
        assert min(mass) >= 0 and sum(mass) == 1
        assert mass[1] + mass[3] == mass[2] + mass[3] == Fraction(1, 2)
        assert mass[1] + mass[2] + 2 * mass[3] == 1
        assert mass[3] == probability
    print("Equal marginals and mean; shortfall probabilities:", *probabilities)
