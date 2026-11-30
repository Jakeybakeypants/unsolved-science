import argparse
import json
from urllib.request import urlopen


def check_source():
    parser = argparse.ArgumentParser(description="Reproduce the exact synthetic witness.")
    parser.add_argument("--offline", action="store_true")
    if not parser.parse_args().offline:
        with urlopen("https://api.openalex.org/works/https://doi.org/10.1177/00317217211051136", timeout=20) as response:
            work = json.load(response)
        assert work["doi"].lower() == "https://doi.org/10.1177/00317217211051136"
        print(work["display_name"])


def observed(levels):
    return tuple(tuple(min(level, 4) for level in wave) for wave in levels)


if __name__ == "__main__":
    fadeout = ((2, 3), (4, 4))
    persistence = ((2, 3), (4, 5))
    check_source()
    assert observed(fadeout) == observed(persistence) == ((2, 3), (4, 4))
    latent_gaps = tuple(waves[-1][1] - waves[-1][0] for waves in (fadeout, persistence))
    assert latent_gaps == (0, 1)
    print("Identical capped trajectories; latent follow-up gaps:", *latent_gaps)
